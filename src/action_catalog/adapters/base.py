"""What a product adapter declares. The pipeline is generic; an adapter holds what differs."""

from __future__ import annotations

from dataclasses import dataclass

from playwright.sync_api import Page


@dataclass(frozen=True)
class ProductAdapter:
    name: str
    # Public surface
    api_base: str
    api_key_header: str
    api_key_var: str
    spec_url: str
    smoke_path: str  # a read-only endpoint that proves the key works
    # Private surface
    app_url: str
    app_host: str
    email_var: str
    password_var: str
    totp_var: str = ""  # optional base32 TOTP secret, for automatic sign-in with 2FA
    # Paths on the app host that are still part of signing in (2FA, device checks)
    auth_path_prefixes: tuple[str, ...] = ("/login", "/2fa")
    # An authenticated, read-only endpoint. 2xx with the session cookies = signed in.
    # This is the source of truth; URL heuristics only decide when to try it.
    session_probe_url: str = ""
    # Learned by `catalog auth-diagnose`. Safe default: never open the profile headless
    # until the diagnosis shows the product accepts it.
    headless_safe: bool = False
    # Regexes for the product's secret formats (API keys); scan-secrets fails on a match.
    secret_patterns: tuple[str, ...] = ()
    # Spec tags whose operations need a paid plan (plan_gated heuristic for documented actions)
    plan_gated_tags: tuple[str, ...] = ()
    # Capture: which hosts carry the app's own API calls, and what must never be sent.
    capture_host_suffix: str = ""
    capture_ignore_hosts: tuple[str, ...] = ()
    capture_ignore_paths: tuple[str, ...] = ("/cdn-cgi/",)  # CDN beacons, not product calls
    # Matched against the URL path. Errs on the side of blocking.
    danger_patterns: tuple[str, ...] = (
        r"send",  # campaigns, tests, transactional, sender verification emails
        r"schedul",
        r"logout|sign-?out",  # would end the broker's session
        r"password|2fa|two-factor|mfa",
        r"payment|billing|checkout|subscription|upgrade|invoice|credit",
        r"invit",  # emails other people
        r"api-?key",
    )
    # Also matched against the request body. Kept narrow: words like "subscription" are
    # ordinary field values (a sign-up form has "type": "subscription").
    danger_body_patterns: tuple[str, ...] = (r"\bsend(Now|Test|Campaign)?\b", r"schedul")

    def is_signed_in(self, page: Page) -> bool:
        """Cheap pre-check: the page is inside the app, not on a sign-in screen."""
        from urllib.parse import urlparse

        url = urlparse(page.url)
        if url.hostname != self.app_host:
            return False
        if url.path.startswith(self.auth_path_prefixes):
            return False
        return page.locator("input[type=password]").count() == 0
