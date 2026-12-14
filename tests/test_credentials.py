import pytest

from action_catalog.core.credentials import EnvProvider, MissingCredential, require


def test_env_provider_reads_and_treats_blank_as_missing(monkeypatch):
    monkeypatch.setenv("X_SET", "value")
    monkeypatch.setenv("X_BLANK", "  ")
    p = EnvProvider(dotenv_path="/nonexistent")
    assert p.get("X_SET") == "value"
    assert p.get("X_BLANK") is None


def test_require_raises_without_leaking(monkeypatch):
    monkeypatch.delenv("X_MISSING", raising=False)
    with pytest.raises(MissingCredential, match="X_MISSING is not set"):
        require("X_MISSING", EnvProvider(dotenv_path="/nonexistent"))
