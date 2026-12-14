"""Session broker: one sign-in, saved locally, reused by every agent.

Agents never see the password. They load the saved session.
A session counts as valid only when an authenticated probe endpoint answers 2xx.

What `catalog auth-diagnose` showed for Brevo, and why this module looks the way it does:
  - exported cookies work over plain HTTP, but only with the signing-in browser's user agent;
  - the auth cookie does not rotate, so one exported copy can be shared by every agent;
  - headless Chrome touching the session gets it logged out, so the profile is never headless.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, Page, sync_playwright
from playwright.sync_api import Error as PlaywrightError

from action_catalog.adapters import ProductAdapter
from action_catalog.core.credentials import get_provider
from action_catalog.core.http import make_client

AUTH_DIR = Path(os.environ.get("CATALOG_AUTH_DIR", ".auth"))  # override to test a fresh sign-in
# Use the locally installed Chrome; set PLAYWRIGHT_CHANNEL="" to use bundled Chromium.
CHANNEL = os.environ.get("PLAYWRIGHT_CHANNEL", "chrome") or None
BROWSER_HEADERS = {"accept": "application/json, text/plain, */*"}


def state_path(adapter: ProductAdapter) -> Path:
    return AUTH_DIR / f"{adapter.name}.json"


def meta_path(adapter: ProductAdapter) -> Path:
    return AUTH_DIR / f"{adapter.name}.meta.json"


def user_agent(adapter: ProductAdapter) -> str | None:
    path = meta_path(adapter)
    return json.loads(path.read_text()).get("user_agent") if path.exists() else None


def _open(page: Page, url: str) -> None:
    """Navigate without waiting for full load: SPAs may keep connections open forever."""
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    except PlaywrightError:
        pass  # a human can still sign in; callers poll the page state


def _probe_in_browser(context: BrowserContext, adapter: ProductAdapter) -> bool:
    try:
        r = context.request.get(adapter.session_probe_url, headers=_app_headers(adapter))
        return r.ok
    except PlaywrightError:
        return False


def _app_headers(adapter: ProductAdapter) -> dict[str, str]:
    origin = f"https://{adapter.app_host}"
    headers = {**BROWSER_HEADERS, "origin": origin, "referer": origin + "/"}
    if ua := user_agent(adapter):
        headers["user-agent"] = ua  # the product rejects sessions used under another UA
    return headers


def profile_dir(adapter: ProductAdapter) -> Path:
    """A persistent browser profile, so the product always sees the same device."""
    return AUTH_DIR / f"{adapter.name}-profile"


def launch_profile(
    p, adapter: ProductAdapter, headless: bool, profile: Path | None = None, args: list[str] = ()
) -> BrowserContext:
    """The one place a signed-in profile is opened, so headless_safe is always enforced."""
    if headless and not adapter.headless_safe:
        raise RuntimeError(f"{adapter.name} rejects headless sessions; open the profile headed")
    return p.chromium.launch_persistent_context(
        str(profile or profile_dir(adapter)), headless=headless, channel=CHANNEL, args=list(args)
    )


def _export(context: BrowserContext, page: Page, adapter: ProductAdapter) -> Path:
    """Save cookies plus the browser's user agent, which HTTP clients must reuse."""
    path = state_path(adapter)
    context.storage_state(path=str(path))
    meta = {"user_agent": page.evaluate("navigator.userAgent"), "signed_in_at": time.time()}
    meta_path(adapter).write_text(json.dumps(meta))
    for f in (path, meta_path(adapter)):
        f.chmod(0o600)
    return path


def _fill_first(page: Page, selectors: list[str], value: str) -> bool:
    for sel in selectors:
        loc = page.locator(sel).first
        try:
            if loc.count() and loc.is_visible():
                loc.fill(value)
                return True
        except PlaywrightError:
            continue
    return False


def _auto_step(page: Page, adapter: ProductAdapter, state: dict) -> None:
    """One pass of automatic sign-in: fill what is on screen, from the credential provider."""
    from action_catalog.core.credentials import require

    provider = get_provider()
    if not state.get("email") and _fill_first(
        page,
        ["input[type=email]", "input[name=email]", "input[autocomplete=username]"],
        require(adapter.email_var, provider),
    ):
        state["email"] = True
        if not page.locator("input[type=password]").count():
            page.keyboard.press("Enter")  # two-step forms ask for the email first
            return
    if not state.get("password") and _fill_first(
        page, ["input[type=password]"], require(adapter.password_var, provider)
    ):
        state["password"] = True
        page.keyboard.press("Enter")
        return
    secret = provider.get(adapter.totp_var)
    otp = ["input[autocomplete=one-time-code]", "input[name*=code i]", "input[inputmode=numeric]"]
    if secret and not state.get("totp") and _fill_first(page, otp, _totp(secret)):
        state["totp"] = True
        page.keyboard.press("Enter")


def _totp(secret: str) -> str:
    import pyotp

    return pyotp.TOTP(secret).now()


def manual_login(adapter: ProductAdapter, timeout_s: int = 300, auto: bool = False) -> Path:
    """Open the profile headed and wait until fully signed in, then export the session.

    auto=True fills email, password and TOTP from the credential provider. Anything it
    cannot do (captcha, emailed device code) is left to a human in the same window.
    """
    AUTH_DIR.mkdir(exist_ok=True)
    with sync_playwright() as p:
        context = launch_profile(p, adapter, headless=False)
        page = context.pages[0] if context.pages else context.new_page()
        _open(page, adapter.app_url)
        last_url = ""
        auto_state: dict = {}
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            page.wait_for_timeout(2000)
            if page.url != last_url:  # trace the hosts the sign-in flow goes through
                last_url = page.url
                u = urlsplit(last_url)
                print(f"  at {u.hostname}{u.path}", flush=True)
                if (
                    auto
                    and u.path.startswith(adapter.auth_path_prefixes)
                    and not get_provider().get(adapter.totp_var)
                ):
                    print("  device check needs a human: finish it in the window", flush=True)
            if auto and not adapter.is_signed_in(page):
                try:
                    _auto_step(page, adapter, auto_state)
                except PlaywrightError:
                    pass
            if adapter.is_signed_in(page) and _probe_in_browser(context, adapter):
                page.wait_for_timeout(3000)  # let the app finish any post-login token swap
                path = _export(context, page, adapter)
                context.close()
                return path
        context.close()
    raise TimeoutError(f"No completed sign-in within {timeout_s}s")


def session_cookies(adapter: ProductAdapter) -> dict[str, str]:
    """Cookies from the saved session that the product's domains accept."""
    root = adapter.app_host.split(".", 1)[1]  # app.brevo.com -> brevo.com
    state = json.loads(state_path(adapter).read_text())
    return {
        c["name"]: c["value"] for c in state["cookies"] if c["domain"].lstrip(".").endswith(root)
    }


def check_session(adapter: ProductAdapter) -> bool:
    """Plain HTTP, no browser: does the probe endpoint accept the saved session?"""
    if not state_path(adapter).exists() or not user_agent(adapter):
        return False
    with make_client(cookies=session_cookies(adapter), headers=_app_headers(adapter)) as c:
        return c.get(adapter.session_probe_url).is_success


def refresh_identity(adapter: ProductAdapter) -> int:
    """Store the account owner's personal values (gitignored) so they can be scrubbed."""
    from action_catalog.discover.sanitize import identity_values

    with make_client(cookies=session_cookies(adapter), headers=_app_headers(adapter)) as c:
        r = c.get(adapter.session_probe_url)
    r.raise_for_status()
    values = identity_values(r.json())
    if email := get_provider().get(adapter.email_var):
        values.add(email)
    meta = json.loads(meta_path(adapter).read_text())
    meta["identity"] = sorted(values)
    meta_path(adapter).write_text(json.dumps(meta))
    return len(values)


def save_identity(adapter: ProductAdapter, values: set[str]) -> None:
    meta = json.loads(meta_path(adapter).read_text())
    meta["identity"] = sorted(values)  # recomputed on every sanitize run
    meta_path(adapter).write_text(json.dumps(meta))


def ensure_session(adapter: ProductAdapter) -> bool:
    """Valid over HTTP. When it expires (about 15 days for Brevo), run `catalog login` again."""
    return check_session(adapter)
