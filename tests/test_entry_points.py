import importlib
import tomllib
from pathlib import Path

import pytest

from action_catalog.adapters import get_adapter, known_adapters

SCRIPTS = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())["project"][
    "scripts"
]


@pytest.mark.parametrize("name", sorted(SCRIPTS))
def test_console_scripts_resolve(name):
    module, _, attr = SCRIPTS[name].partition(":")
    assert callable(getattr(importlib.import_module(module), attr))


def test_adapters_are_found_by_file_name():
    assert "brevo" in known_adapters()
    assert get_adapter("brevo").name == "brevo"
    with pytest.raises(ValueError, match="No adapter"):
        get_adapter("nope")
