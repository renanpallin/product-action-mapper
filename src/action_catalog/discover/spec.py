from __future__ import annotations

from pathlib import Path

import yaml

from action_catalog.adapters import ProductAdapter
from action_catalog.core.http import make_client
from action_catalog.core.paths import paths


def fetch_spec(adapter: ProductAdapter) -> tuple[Path, int]:
    """Download the public API spec. Returns its path and operation count."""
    with make_client(timeout=60, follow_redirects=True) as c:
        r = c.get(adapter.spec_url)
    r.raise_for_status()
    path = paths(adapter.name).spec
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(r.text)
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    spec = yaml.load(r.text, Loader=loader)
    methods = {"get", "post", "put", "patch", "delete"}
    ops = sum(1 for item in spec.get("paths", {}).values() for m in item if m in methods)
    return path, ops
