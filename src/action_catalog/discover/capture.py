"""Capture broker: the one signed-in browser that explorer agents drive.

It opens the product's persistent profile headed, exposes a CDP endpoint so explorer
agents (Playwright MCP, `--cdp-endpoint`) attach to this same browser, and records every
API call the app makes. Dangerous requests (sends, payments, deletes...) are recorded and
then aborted, so they never reach the product.

Raw records go to captures/raw/<product>/ (gitignored): they still hold cookies and personal data.
`catalog sanitize` produces the scrubbed copies that are allowed into the repo.
"""

from __future__ import annotations

import json
import re
import shutil
import signal
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Request, Route, sync_playwright

from action_catalog.adapters import ProductAdapter
from action_catalog.auth import session as S
from action_catalog.core.paths import paths

CDP_PORT = 9333
MAX_BODY = 256 * 1024
STATIC_PATH = re.compile(r"\.(js|mjs|css|map|svg|png|jpe?g|gif|webp|ico|woff2?|ttf|mp3|wav)$", re.I)
API_TYPES = {"xhr", "fetch"}


def worker_port(worker: int) -> int:
    return CDP_PORT + worker


def worker_profile(adapter: ProductAdapter, worker: int) -> Path:
    """Worker 0 uses the signed-in profile; others get a fresh copy of it.

    Copies are safe for Brevo: auth-diagnose showed the auth cookie does not rotate and a
    copy does not revoke the original (steps D and F).
    """
    base = S.profile_dir(adapter)
    if worker == 0:
        return base
    copy = base.with_name(f"{base.name}-w{worker}")
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(base, copy, ignore=shutil.ignore_patterns("Singleton*", "*.lock", "lockfile"))
    return copy


def raw_dir(adapter: ProductAdapter) -> Path:
    return paths(adapter.name).raw


def is_api_call(adapter: ProductAdapter, request: Request) -> bool:
    url = urlsplit(request.url)
    host = url.hostname or ""
    if not host.endswith(adapter.capture_host_suffix) or host in adapter.capture_ignore_hosts:
        return False
    if url.path.startswith(adapter.capture_ignore_paths) or STATIC_PATH.search(url.path):
        return False  # CDN beacons and static assets some apps load with fetch()
    return request.resource_type in API_TYPES


def is_dangerous(adapter: ProductAdapter, method: str, url: str, body: str | None) -> str | None:
    """Return the matched rule when a request must not reach the product."""
    if method == "DELETE":
        return "DELETE method"
    if method == "GET":
        return None
    path = urlsplit(url).path
    for pattern in adapter.danger_patterns:
        if re.search(pattern, path, re.IGNORECASE):
            return f"pattern {pattern!r}"
    for pattern in adapter.danger_body_patterns:
        if body and re.search(pattern, body, re.IGNORECASE):
            return f"body pattern {pattern!r}"
    return None


class Recorder:
    def __init__(self, adapter: ProductAdapter, label: str) -> None:
        self.adapter = adapter
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        raw_dir(adapter).mkdir(parents=True, exist_ok=True)
        self.path = raw_dir(adapter) / f"{stamp}-{label}.jsonl"
        self.file = self.path.open("a")
        self.count = 0
        self.blocked = 0

    def write(self, record: dict) -> None:
        self.file.write(json.dumps(record) + "\n")
        self.file.flush()
        self.count += 1

    def base(self, request: Request) -> dict:
        frame_url = ""
        try:
            frame_url = request.frame.url
        except Exception:  # noqa: BLE001  (service workers have no frame)
            pass
        return {
            "ts": time.time(),
            "page": frame_url,
            "method": request.method,
            "url": request.url,
            "type": request.resource_type,
            "request_headers": request.headers,
            "request_body": (request.post_data or "")[:MAX_BODY] or None,
        }

    def on_finished(self, request: Request) -> None:
        if not is_api_call(self.adapter, request):
            return
        record = self.base(request)
        response = request.response()
        if response is None:
            return
        record["status"] = response.status
        record["response_headers"] = response.headers
        ctype = response.headers.get("content-type", "")
        if "json" in ctype or "text" in ctype:
            try:
                record["response_body"] = response.text()[:MAX_BODY]
            except Exception:  # noqa: BLE001  (body evicted or redirect)
                record["response_body"] = None
        self.write(record)

    def on_failed(self, request: Request) -> None:
        if is_api_call(self.adapter, request):
            self.write({**self.base(request), "status": None, "failure": request.failure})

    def guard(self, route: Route, request: Request) -> None:
        rule = None
        if is_api_call(self.adapter, request):
            rule = is_dangerous(self.adapter, request.method, request.url, request.post_data)
        if rule:
            self.blocked += 1
            self.write({**self.base(request), "status": None, "blocked": rule})
            print(f"  blocked {request.method} {urlsplit(request.url).path} ({rule})", flush=True)
            route.abort("blockedbyclient")
        else:
            route.continue_()


def serve(adapter: ProductAdapter, label: str = "explore", worker: int = 0) -> Path:
    """Run until interrupted. Explorer agents attach at http://localhost:<9333 + worker>."""
    if not S.check_session(adapter):
        raise RuntimeError("No valid session. Run `catalog login` first.")
    port = worker_port(worker)
    recorder = Recorder(adapter, f"{label}-w{worker}")
    stop = {"now": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(now=True))
    with sync_playwright() as p:
        ctx = S.launch_profile(
            p,
            adapter,
            headless=False,
            profile=worker_profile(adapter, worker),
            args=[f"--remote-debugging-port={port}"],
        )
        ctx.route("**/*", recorder.guard)
        ctx.on("requestfinished", recorder.on_finished)
        ctx.on("requestfailed", recorder.on_failed)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        S._open(page, adapter.app_url)
        print(f"broker ready: cdp=http://localhost:{port} log={recorder.path}", flush=True)
        try:
            while not stop["now"]:
                page.wait_for_timeout(1000)
        except KeyboardInterrupt:
            pass
        finally:
            print(f"recorded {recorder.count} calls, blocked {recorder.blocked}", flush=True)
            recorder.file.close()
            ctx.close()
    return recorder.path
