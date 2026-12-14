"""Assemble products/<product>/catalog/catalog.json from documented and discovered actions."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from action_catalog.adapters import ProductAdapter
from action_catalog.build.dependencies import infer_dependencies
from action_catalog.core.models import Action, Catalog, Verification, fingerprint
from action_catalog.core.paths import paths
from action_catalog.discover.documented import import_openapi


def load_discovered(path: Path) -> list[Action]:
    """Discovered actions from a JSON list of Action dicts; empty if the file is missing."""
    if not path.exists():
        return []
    return [Action.model_validate(item) for item in json.loads(path.read_text())]


def apply_overlay(actions: list[Action], path: Path) -> None:
    """Merge replay and fresh-agent results. Only these may move an action past observed."""
    if not path.exists():
        return
    overlay = json.loads(path.read_text())
    for a in actions:
        entry = overlay.get(a.id)
        if entry and entry.get("fingerprint") == fingerprint(a):
            a.verification = Verification.model_validate(entry)
            if "plan_gated:" in (a.verification.note or ""):
                a.plan_gated = True  # proven by the product's own refusal, not guessed


def _previous_timestamp_if_unchanged(path: Path, catalog: Catalog) -> datetime:
    """Keep the old generated_at when no action changed, so rebuilds give clean diffs."""
    if path.exists():
        old = Catalog.model_validate_json(path.read_text())
        if old.documented == catalog.documented and old.discovered == catalog.discovered:
            return old.generated_at
    return catalog.generated_at


def build_catalog(adapter: ProductAdapter, root: Path = Path(".")) -> Catalog:
    """Build the catalog and write catalog.json and schema.json."""
    p = paths(adapter.name, root)
    documented = import_openapi(p.spec, adapter)
    discovered = load_discovered(p.discovered)
    infer_dependencies(documented + discovered)
    apply_overlay(documented + discovered, p.overlay)
    catalog = Catalog(
        product=adapter.name,
        generated_at=datetime.now(UTC),
        documented=sorted(documented, key=lambda a: a.id),
        discovered=sorted(discovered, key=lambda a: a.id),
    )
    catalog.generated_at = _previous_timestamp_if_unchanged(p.catalog, catalog)
    p.catalog_dir.mkdir(parents=True, exist_ok=True)
    p.catalog.write_text(catalog.model_dump_json(indent=2) + "\n")
    schema = json.dumps(Catalog.model_json_schema(), indent=2)
    p.schema.write_text(schema + "\n")
    return catalog
