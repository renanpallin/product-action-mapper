"""Credential providers.

Every secret is read through a provider, so the env-var default can be swapped
for a real vault without touching callers. Pick one with CREDENTIALS_PROVIDER.
"""

from __future__ import annotations

import os
from typing import Protocol

from dotenv import load_dotenv


class MissingCredential(RuntimeError):
    pass


class CredentialProvider(Protocol):
    def get(self, name: str) -> str | None: ...


class EnvProvider:
    """Reads from the process environment, after loading a local .env if present."""

    def __init__(self, dotenv_path: str | None = None) -> None:
        load_dotenv(dotenv_path, override=False)

    def get(self, name: str) -> str | None:
        value = os.environ.get(name, "").strip()
        return value or None


_PROVIDERS: dict[str, type] = {"env": EnvProvider}


def get_provider() -> CredentialProvider:
    kind = os.environ.get("CREDENTIALS_PROVIDER", "env")
    try:
        return _PROVIDERS[kind]()
    except KeyError:
        raise ValueError(f"Unknown CREDENTIALS_PROVIDER: {kind!r}") from None


def require(name: str, provider: CredentialProvider | None = None) -> str:
    value = (provider or get_provider()).get(name)
    if value is None:
        raise MissingCredential(f"{name} is not set. See .env.example.")
    return value
