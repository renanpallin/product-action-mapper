"""Scrub raw captures before anything reaches tracked files, and scan for leaks.

Raw records (captures/raw, gitignored) hold cookies, tokens and personal data.
`sanitize_file` writes a scrubbed copy under discovery/traces/. `scan_for_secrets` looks for the
*actual* secret values (session cookies, API key) in files that would be committed.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from action_catalog.adapters import ProductAdapter
from action_catalog.auth import session as S
from action_catalog.core.credentials import get_provider

REDACTED = "<redacted>"
SENSITIVE_KEY = re.compile(
    r"pass(word)?|token|secret|api.?key|^key$|private.?key|auth|session|cookie|signature|csrf|"
    r"xsrf|bearer|otp",
    re.IGNORECASE,
)
PII_KEY = re.compile(
    r"^(e.?mail|f.?name|l.?name|first.?name|last.?name|full.?name|given.?name|family.?name|"
    r"display.?name|owner.?name|from.?name|reply.?to|phone|mobile|sms|address|street|city|zip|"
    r"postal.?code|ip(.?address)?|company.?name|organization.?name|user.?name|login)$",
    re.IGNORECASE,
)
# The account's own identifiers: not secrets, but they tie evidence to one account.
ACCOUNT_ID_KEY = re.compile(
    r"^(client.?id|account.?id|(sib.?)?organization.?id|user.?id|user.?hash|(updated|created).?ip)$",
    re.IGNORECASE,
)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
KEEP_HEADERS = {"content-type", "accept"}


def looks_like_identity(v: str) -> bool:
    """A value learned from a PII field is scrubbed everywhere only if it looks like a person:
    a full name, an email, or a handle with digits. Single words ("owner", "Mail", "Phone")
    are field labels far more often than names, and would corrupt URLs and payloads."""
    if len(v) < 4 or v.endswith("@example.com"):
        return False
    return "@" in v or any(c.isdigit() for c in v) or _is_full_name(v)


def _is_full_name(v: str) -> bool:
    words = v.split()
    return 2 <= len(words) <= 4 and all(w[:1].isupper() and w.isalpha() for w in words)


def identity_values(obj: Any) -> set[str]:
    """Strings under personal-data keys (and their words), e.g. the account owner's name."""
    found: set[str] = set()

    def walk(key: str, v: Any) -> None:
        if isinstance(v, dict):
            for k, x in v.items():
                walk(k, x)
        elif isinstance(v, list):
            for x in v:
                walk(key, x)
        elif ACCOUNT_ID_KEY.match(key) and isinstance(v, (str, int)) and len(str(v)) >= 6:
            found.add(str(v))  # also scrubbed where it shows up inside URLs and text
        elif isinstance(v, str) and PII_KEY.match(key) and len(v) > 2:
            found.add(v)
            found.update(w for w in re.split(r"[\s@.]+", v) if len(w) >= 3)

    walk("", obj)
    return {v for v in found if v.lower() not in {"com", "example", "gmail", "true", "false"}}


def account_identity(adapter: ProductAdapter) -> set[str]:
    path = S.meta_path(adapter)
    return set(json.loads(path.read_text()).get("identity", [])) if path.exists() else set()


class Scrubber:
    def __init__(self, identity: set[str] | None = None) -> None:
        # PII values: the account owner's (from login) plus any seen under PII keys
        self.identity: set[str] = set(identity or ())

    def value(self, key: str, v: Any) -> Any:
        if isinstance(v, dict):
            return {k: self.value(k, x) for k, x in v.items()}
        if isinstance(v, list):
            return [self.value(key, x) for x in v]
        if ACCOUNT_ID_KEY.match(key) and isinstance(v, (str, int)) and not isinstance(v, bool):
            return f"<{key}>"
        if not isinstance(v, str):
            return v
        if SENSITIVE_KEY.search(key):
            return REDACTED
        if PII_KEY.match(key) and not v.endswith("@example.com"):
            if looks_like_identity(v):
                self.identity.add(v)
                if _is_full_name(v):  # catch the first or last name on its own elsewhere
                    self.identity.update(w for w in v.split() if len(w) >= 4)
            return f"<{key}>"
        return self.text(v)

    def text(self, s: str) -> str:
        s = EMAIL.sub(lambda m: m[0] if m[0].endswith("@example.com") else "<email>", s)
        for ident in sorted(self.identity, key=len, reverse=True):  # full name before parts
            # whole words only: "Mail" must not turn "email-campaign" into "e<pii>-campaign"
            s = re.sub(rf"(?<!\w){re.escape(ident)}(?!\w)", "<pii>", s, flags=re.IGNORECASE)
        return s

    def body(self, raw: str | None) -> Any:
        if not raw:
            return None
        try:
            return self.value("", json.loads(raw))
        except json.JSONDecodeError:
            if "=" in raw and "&" in raw:  # form-encoded
                pairs = parse_qsl(raw, keep_blank_values=True)
                return {k: self.value(k, v) for k, v in pairs}
            return self.text(raw[:2000])

    def url(self, url: str) -> str:
        parts = urlsplit(url)
        query = [
            (k, REDACTED if SENSITIVE_KEY.search(k) else self.text(v))
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
        ]
        return urlunsplit(parts._replace(path=self.text(parts.path), query=urlencode(query)))

    def headers(self, headers: dict[str, str] | None) -> dict[str, str]:
        out = {}
        for k, v in (headers or {}).items():
            k = k.lower()
            if k in ("cookie", "set-cookie", "user-agent", "referer", "origin"):
                continue
            if SENSITIVE_KEY.search(k):
                out[k] = REDACTED
            elif k in KEEP_HEADERS or k.startswith("x-"):
                out[k] = self.text(v)
        return out

    def record(self, r: dict) -> dict:
        out = {
            "ts": r.get("ts"),
            "page": self.url(r["page"]) if r.get("page") else None,
            "method": r["method"],
            "url": self.url(r["url"]),
            "status": r.get("status"),
            "request_headers": self.headers(r.get("request_headers")),
            "request_body": self.body(r.get("request_body")),
            "response_body": self.body(r.get("response_body")),
        }
        for k in ("blocked", "failure"):
            if r.get(k):
                out[k] = r[k]
        return out


def learn_identity(raw_files: list[Path]) -> set[str]:
    """Personal values seen under PII keys in any capture, to be scrubbed from all of them.

    Learning per file is not enough: a name can sit under `fname` in one capture and under a
    plain `name` in another.
    """
    scrubber = Scrubber()
    for raw in raw_files:
        for line in raw.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                scrubber.body(r.get("response_body"))
                scrubber.body(r.get("request_body"))
    return scrubber.identity


def sanitize_file(raw: Path, out_dir: Path, identity: set[str] | None = None) -> Path:
    scrubber = Scrubber(identity)
    records = [json.loads(line) for line in raw.read_text().splitlines() if line.strip()]
    # Two passes: learn identity values first, so they are scrubbed in every record.
    for r in records:
        scrubber.body(r.get("response_body"))
        scrubber.body(r.get("request_body"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / raw.name
    out.write_text("".join(json.dumps(scrubber.record(r)) + "\n" for r in records))
    return out


def looks_secret(value: str) -> bool:
    """High-entropy token, not a flag, URL or locale (e.g. first_referrer, userTimeZone)."""
    if len(value) < 16 or "/" in value or " " in value:
        return False
    has_digit = any(c.isdigit() for c in value)
    has_alpha = any(c.isalpha() for c in value)
    counts = {c: value.count(c) for c in set(value)}
    entropy = -sum(n / len(value) * math.log2(n / len(value)) for n in counts.values())
    return has_digit and has_alpha and entropy > 3.0


def known_secrets(adapter: ProductAdapter) -> dict[str, str]:
    """The real secret values that must never appear in the repo."""
    secrets = {}
    for var in (adapter.api_key_var, adapter.email_var, adapter.password_var):
        if v := get_provider().get(var):
            secrets[var] = v
    for value in account_identity(adapter):
        if len(value) >= 4:
            secrets[f"identity:{value[:2]}…"] = value
    if S.state_path(adapter).exists():
        for name, value in S.session_cookies(adapter).items():
            if looks_secret(value):
                secrets[f"cookie:{name}"] = value
    return secrets


def scan_for_secrets(adapter: ProductAdapter, paths: list[Path]) -> list[str]:
    secrets = known_secrets(adapter)
    hits = []
    for path in paths:
        if not path.is_file() or path.stat().st_size > 20_000_000:
            continue
        text = path.read_text(errors="ignore")
        for label, value in secrets.items():
            if label.startswith("identity"):
                hit = re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text, re.IGNORECASE)
            else:
                hit = value in text
            if hit:
                hits.append(f"{path}: contains {label}")
        for pattern in adapter.secret_patterns:
            if re.search(pattern, text):
                hits.append(f"{path}: matches the {adapter.name} secret pattern {pattern!r}")
    return hits


def scrub_json_file(path: Path, identity: set[str]) -> None:
    """Scrub an agent-written JSON report in place (area maps, explorer reports)."""
    scrubber = Scrubber(identity)
    path.write_text(json.dumps(scrubber.value("", json.loads(path.read_text())), indent=2))
