"""Catalog schema. The JSON Schema in catalog/schema.json is exported from these models.

Templates use `{{name}}` placeholders. A placeholder that is the whole string is replaced
by the param's value as-is (object, list, number); inside a longer string it is
stringified. Auth is never part of a template: the executor adds it from the action's `auth` field.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class Auth(StrEnum):
    api_key = "api_key"  # public REST API, key from the credential provider
    session = "session"  # web app internal endpoints, signed-in session from the broker


class Status(StrEnum):
    documented = "documented"  # exists in the API spec only
    observed = "observed"  # seen in real traffic
    replayed_ok = "replayed_ok"  # a replay or a fresh agent ran it and it worked
    replayed_failed = "replayed_failed"  # a replay or a fresh agent ran it and it failed


class RequestTemplate(BaseModel):
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    url: str = Field(description="Absolute URL; path params as {{name}}")
    query: dict[str, str] = Field(default_factory=dict, description="Values may be templates")
    headers: dict[str, str] = Field(default_factory=dict)
    body: Any | None = Field(default=None, description="JSON body template, or None")


class Verification(BaseModel):
    status: Status
    by: Literal["replay", "fresh_agent"] | None = None
    at: datetime | None = None
    evidence: list[str] = Field(default_factory=list, description="Repo paths to evidence")
    note: str | None = None


class Source(BaseModel):
    kind: Literal["openapi", "capture"]
    ref: str = Field(description="operationId + path for openapi, METHOD host/path for capture")


class Action(BaseModel):
    id: str = Field(description="Stable id: <domain>.<verb>_<object>")
    name: str
    description: str
    domain: str
    auth: Auth
    request: RequestTemplate
    params: dict[str, Any] = Field(description="JSON Schema of the params object")
    produces: dict[str, str] = Field(
        default_factory=dict, description="Output name -> JSONPath into the response"
    )
    consumes: dict[str, str] = Field(
        default_factory=dict, description="Param name -> '<action_id>.<output>' it comes from"
    )
    same_as: str | None = Field(
        default=None, description="For a discovered action: the documented action it duplicates"
    )
    destructive: bool = Field(description="Sends, deletes or costs money")
    idempotent: bool
    plan_gated: bool = False
    side_effects: list[str] = Field(default_factory=list)
    verification: Verification
    source: Source


def fingerprint(action: Action) -> str:
    """Hash of what is executed. A verification only counts for the definition it ran."""
    import hashlib
    import json

    payload = json.dumps([action.request.model_dump(), action.params], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


class Catalog(BaseModel):
    product: str
    generated_at: datetime
    documented: list[Action] = Field(description="From the public API spec")
    discovered: list[Action] = Field(description="From observed web app traffic")

    def all(self) -> list[Action]:
        return [*self.documented, *self.discovered]

    def get(self, action_id: str) -> Action | None:
        return next((a for a in self.all() if a.id == action_id), None)
