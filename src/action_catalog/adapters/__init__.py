"""Per-product adapters. The pipeline is generic; an adapter holds what differs.

Adding a product is one file: `adapters/<product>.py` defining a module-level
`ProductAdapter` (see `brevo.py`). It is found by name, with no registry to edit.
"""

from __future__ import annotations

import importlib
import pkgutil

from action_catalog.adapters.base import ProductAdapter

__all__ = ["ProductAdapter", "get_adapter", "known_adapters"]


def known_adapters() -> list[str]:
    return sorted(m.name for m in pkgutil.iter_modules(__path__) if m.name != "base")


def get_adapter(name: str) -> ProductAdapter:
    if name not in known_adapters():
        raise ValueError(f"No adapter for {name!r}. Known: {known_adapters()}")
    module = importlib.import_module(f"{__name__}.{name}")
    found = [v for v in vars(module).values() if isinstance(v, ProductAdapter)]
    if len(found) != 1:
        raise ValueError(f"adapters/{name}.py must define exactly one ProductAdapter")
    return found[0]
