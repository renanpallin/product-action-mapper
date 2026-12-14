"""Find (and optionally delete) objects our runs created, recognized by their name prefix.

Explorers, scenarios and fresh agents name everything with a test prefix
(`zz-catalog-test-...`, `zz-agent-...`). Nothing without that prefix is ever touched.
"""

from __future__ import annotations

import json

from action_catalog.adapters import ProductAdapter
from action_catalog.core.models import Catalog
from action_catalog.core.paths import paths
from action_catalog.runtime import executor
from action_catalog.verify.replay import jsonpath


def _label(item: dict, path: str) -> str:
    value = jsonpath(item, "$." + path)
    return value if isinstance(value, str) else ""


def find_leftovers(adapter: ProductAdapter, catalog: Catalog) -> list[dict]:
    spec = json.loads(paths(adapter.name).cleanup.read_text())
    found = []
    for res in spec["resources"]:
        result = executor.execute(adapter, catalog.get(res["list"]), res["params"])
        items = jsonpath(result.body, res["items"]) if result.ok else None
        for item in items or []:
            label = _label(item, res["label"])
            if label.lower().startswith(tuple(spec["prefixes"])):
                found.append({**res, "label_value": label, "id_value": item.get(res["id"])})
    return found


def delete(adapter: ProductAdapter, catalog: Catalog, leftovers: list[dict]) -> int:
    deleted = 0
    for x in leftovers:
        params = {x["delete_param"]: x["id_value"]}
        result = executor.execute(adapter, catalog.get(x["delete"]), params)
        deleted += result.ok
    return deleted
