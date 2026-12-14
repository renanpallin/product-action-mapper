"""Auth reconnaissance: learn how a product's session behaves before building on it.

One human sign-in, then a fixed sequence of probes, ordered from least to most
likely to break the session. Each probe is followed by a re-check of the original
browser, so if something revokes the session we know exactly which step did it.

Answers:
  - Can a session leave the browser (exported cookies over plain HTTP)?
  - Does using it elsewhere revoke it (fingerprint binding / reuse detection)?
  - Does the session token rotate while the app is open?
  - Does the session survive closing and reopening the same browser profile?
  - Can a second process share the live browser over CDP?

Prints and saves only non-secret facts: status codes, cookie names, short hashes.
"""

from __future__ import annotations

import hashlib
import json
import time
from urllib.parse import urlsplit

import httpx
from playwright.sync_api import BrowserContext, sync_playwright

from action_catalog.adapters import ProductAdapter
from action_catalog.auth import session as S
from action_catalog.core.http import make_client
from action_catalog.core.paths import paths

CDP_PORT = 9333
AUTH_COOKIE_HINTS = ("auth", "session", "token", "sid", "loggedin", "did")


def _cookie_fingerprint(context: BrowserContext, root: str) -> dict[str, str]:
    """Short hashes of auth-looking cookies, to detect rotation without exposing values."""
    out = {}
    for c in context.cookies():
        name = c["name"].lower()
        if c["domain"].lstrip(".").endswith(root) and any(h in name for h in AUTH_COOKIE_HINTS):
            out[f"{c['name']}@{c['domain']}"] = hashlib.sha256(c["value"].encode()).hexdigest()[:8]
    return out


def _probe_fetch(context: BrowserContext, adapter: ProductAdapter) -> int:
    """fetch() from inside an app page: the browser's own network stack and cookies."""
    page = next((p for p in context.pages if urlsplit(p.url).hostname == adapter.app_host), None)
    if page is None:
        return -1
    return page.evaluate(
        "async (u) => (await fetch(u, {credentials: 'include'})).status",
        adapter.session_probe_url,
    )


def _probe_request(context: BrowserContext, adapter: ProductAdapter) -> int:
    """Playwright's request API: shares the context's cookie jar, not its network stack."""
    return context.request.get(
        adapter.session_probe_url, headers=S._app_headers(adapter), max_redirects=0
    ).status


def _probe_httpx(adapter: ProductAdapter, cookies: list[dict], user_agent: str | None) -> int:
    root = adapter.app_host.split(".", 1)[1]
    jar = httpx.Cookies()
    for c in cookies:
        if c["domain"].lstrip(".").endswith(root):
            jar.set(c["name"], c["value"], domain=c["domain"], path=c["path"])
    headers = S._app_headers(adapter)
    if user_agent:
        headers["user-agent"] = user_agent
    with make_client(cookies=jar, headers=headers) as c:
        return c.get(adapter.session_probe_url).status_code


def run(adapter: ProductAdapter, timeout_s: int = 300) -> dict:
    root = adapter.app_host.split(".", 1)[1]
    results: dict = {"product": adapter.name, "steps": []}

    def step(name: str, value, note: str = "") -> None:
        results["steps"].append({"step": name, "result": value, "note": note})
        print(f"  {name:<46} {value}  {note}", flush=True)

    with sync_playwright() as p:
        # 1. Human signs in, in the persistent profile, with a CDP port open.
        ctx = p.chromium.launch_persistent_context(
            str(S.profile_dir(adapter)),
            headless=False,
            channel=S.CHANNEL,
            args=[f"--remote-debugging-port={CDP_PORT}"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        S._open(page, adapter.app_url)
        print("Sign in in the browser window. Leave it open until this finishes.", flush=True)
        deadline = time.monotonic() + timeout_s
        while not (adapter.is_signed_in(page) and _probe_request(ctx, adapter) == 200):
            if time.monotonic() > deadline:
                raise TimeoutError("no completed sign-in")
            page.wait_for_timeout(2000)
        page.wait_for_timeout(3000)
        user_agent = page.evaluate("navigator.userAgent")
        fp0 = _cookie_fingerprint(ctx, root)
        results["auth_cookies"] = sorted(fp0)
        print("Signed in. Running probes:", flush=True)

        # 2. Inside the live browser.
        step("A  fetch inside app page", _probe_fetch(ctx, adapter))
        step("B  playwright request (same context)", _probe_request(ctx, adapter))

        # 3. Second process sharing the live browser over CDP.
        try:
            cdp = p.chromium.connect_over_cdp(f"http://localhost:{CDP_PORT}")
            step("C  CDP-attached client, request", _probe_request(cdp.contexts[0], adapter))
            cdp.close()
        except Exception as e:  # noqa: BLE001
            step("C  CDP-attached client, request", "error", type(e).__name__)
        step("   re-check original (after C)", _probe_fetch(ctx, adapter))

        # 4. Exported snapshot in a fresh context, same browser binary and UA.
        state = ctx.storage_state()
        browser2 = p.chromium.launch(headless=False, channel=S.CHANNEL)
        fresh = browser2.new_context(storage_state=state, user_agent=user_agent)
        step("D  exported state, fresh context", _probe_request(fresh, adapter))
        browser2.close()
        step("   re-check original (after D)", _probe_fetch(ctx, adapter))

        # 5. Exported cookies over plain HTTP, exact browser user agent.
        e = _probe_httpx(adapter, state["cookies"], user_agent)
        step("E  plain HTTP, browser user agent", e)
        step("   re-check original (after E)", _probe_fetch(ctx, adapter))

        # 6. Rotation: watch auth cookies while the app stays open.
        page.reload(wait_until="domcontentloaded")
        page.wait_for_timeout(45_000)
        fp1 = _cookie_fingerprint(ctx, root)
        rotated = sorted(k for k in fp0 if fp1.get(k) != fp0[k])
        step("F  auth cookies rotated within ~45s", rotated or "none")
        step("   re-check original (after F)", _probe_fetch(ctx, adapter))

        # 7. Close and reopen the same profile.
        ctx.close()
        ctx = p.chromium.launch_persistent_context(
            str(S.profile_dir(adapter)), headless=False, channel=S.CHANNEL
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        S._open(page, adapter.app_url)
        page.wait_for_timeout(6000)
        step("G  reopened profile (headed), request", _probe_request(ctx, adapter))
        step("   reopened profile (headed), fetch", _probe_fetch(ctx, adapter))
        # Steps from here on may end the session (on Brevo, headless does). Keep a snapshot
        # so later steps can tell a server-side revocation from a client-side cookie wipe.
        snapshot = ctx.storage_state()["cookies"]
        ctx.close()

        # 8. Headless reopen of the same profile.
        ctx = p.chromium.launch_persistent_context(
            str(S.profile_dir(adapter)), headless=True, channel=S.CHANNEL
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        S._open(page, adapter.app_url)
        page.wait_for_timeout(6000)
        step("H  reopened profile (headless), request", _probe_request(ctx, adapter))
        ctx.close()

        # 9. Was the session revoked on the server, or only wiped from the profile?
        j = _probe_httpx(adapter, snapshot, user_agent)
        step("J  pre-H snapshot, plain HTTP, browser UA", j, "200 = only the profile was wiped")

        # 10. Most likely to trip anomaly detection, so last: plain HTTP, default client UA.
        step("I  pre-H snapshot, plain HTTP, python UA", _probe_httpx(adapter, snapshot, None))
        print("Note: steps H and I can end the session. Run `catalog login` afterwards.")

    out = paths(adapter.name).auth_diagnosis
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2))
    print(f"saved {out}")
    return results
