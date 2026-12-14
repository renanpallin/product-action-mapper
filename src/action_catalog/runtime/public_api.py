from __future__ import annotations

from action_catalog.adapters import ProductAdapter
from action_catalog.core.credentials import require
from action_catalog.core.http import make_client


def client(adapter: ProductAdapter):
    return make_client(
        base_url=adapter.api_base,
        headers={
            adapter.api_key_header: require(adapter.api_key_var),
            "accept": "application/json",
        },
    )


def smoke(adapter: ProductAdapter) -> dict:
    """Call one read-only endpoint. Returns non-identifying facts only."""
    with client(adapter) as c:
        r = c.get(adapter.smoke_path)
    r.raise_for_status()
    body = r.json()
    plans = [p.get("type") for p in body.get("plan", [])] if isinstance(body, dict) else []
    return {"status": r.status_code, "plans": plans}
