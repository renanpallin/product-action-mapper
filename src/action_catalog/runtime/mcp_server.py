"""MCP server: the catalog as three tools any agent can use.

search_actions -> describe_action -> run_action. With hundreds of actions, one tool per
action would flood the agent's context; this keeps it to three (decision 11).
Credentials never pass through the agent: the executor adds them.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer

from action_catalog.adapters import get_adapter
from action_catalog.core.credentials import MissingCredential
from action_catalog.core.models import Action, Catalog
from action_catalog.core.paths import paths
from action_catalog.runtime import executor

PRODUCT = os.environ.get("CATALOG_PRODUCT", "brevo")
CATALOG_PATH = Path(os.environ.get("CATALOG_PATH", paths(PRODUCT).catalog))
# When set (by the fresh-agent test), every run_action call is logged here, scrubbed.
AGENT_LOG = os.environ.get("CATALOG_AGENT_LOG")

mcp = MCPServer(
    "action-catalog",
    instructions=(
        f"Business actions for {PRODUCT}. Find an action with search_actions, read its "
        "contract with describe_action, then call run_action. Params that come from other "
        "actions are listed under 'consumes'. Destructive actions (sends, deletes, payments) "
        "need allow_destructive=true and should only be run when the user asked for them."
    ),
)
_catalog: Catalog | None = None


def catalog() -> Catalog:
    global _catalog
    if _catalog is None:
        _catalog = Catalog.model_validate_json(CATALOG_PATH.read_text())
    return _catalog


def _tokens(text: str) -> list[str]:
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if len(t) > 1]


def _score(action: Action, query: list[str]) -> float:
    fields = {
        3.0: _tokens(f"{action.id} {action.name}"),
        1.0: _tokens(f"{action.domain} {action.description[:400]}"),
    }
    score = 0.0
    for weight, words in fields.items():
        counts = Counter(words)
        score += weight * sum(1 for q in query if any(w.startswith(q) for w in counts))
    return score


def _summary(a: Action) -> dict[str, Any]:
    return {
        "id": a.id,
        "name": a.name,
        "section": "discovered" if a.auth == "session" else "documented",
        "status": a.verification.status,
        "destructive": a.destructive,
        "plan_gated": a.plan_gated,
    }


@mcp.tool()
def search_actions(query: str, limit: int = 10, domain: str | None = None) -> list[dict]:
    """Find actions by what you want to do, e.g. 'add contact to list'. Returns summaries."""
    words = _tokens(query)
    ranked = sorted(
        (a for a in catalog().all() if domain is None or a.domain == domain),
        key=lambda a: (-_score(a, words), a.verification.status != "replayed_ok", a.id),
    )
    return [_summary(a) for a in ranked[:limit] if _score(a, words) > 0]


@mcp.tool()
def describe_action(action_id: str) -> dict:
    """Full contract of one action: params JSON Schema, what it consumes and produces,
    side effects, and how well it has been verified."""
    a = catalog().get(action_id)
    if a is None:
        return {"error": f"unknown action {action_id!r}; use search_actions"}
    return a.model_dump(mode="json", exclude={"source"})


@mcp.tool()
def run_action(action_id: str, params: dict | None = None, allow_destructive: bool = False) -> dict:
    """Run one action with its params (see describe_action). Auth is added for you."""
    a = catalog().get(action_id)
    if a is None:
        return {"error": f"unknown action {action_id!r}; use search_actions"}
    if a.destructive and not allow_destructive:
        return {"error": "destructive action: pass allow_destructive=true if the user asked"}
    try:
        result = executor.execute(get_adapter(PRODUCT), a, params or {}).to_dict()
    except (executor.ParamError, RuntimeError, MissingCredential, httpx.HTTPError) as e:
        result = {"action_id": action_id, "ok": False, "status": None, "error": str(e)}
    _log_call(action_id, result)
    return result


def _log_call(action_id: str, result: dict) -> None:
    if not AGENT_LOG:
        return
    from action_catalog.discover.sanitize import Scrubber, account_identity

    scrub = Scrubber(account_identity(get_adapter(PRODUCT)))
    record = {
        "ts": time.time(),
        "action": action_id,
        "ok": result.get("ok"),
        "status": result.get("status"),
        "error": None
        if result.get("ok")
        else scrub.text(str(result.get("body") or result.get("error"))[:300]),
    }
    with open(AGENT_LOG, "a") as f:
        f.write(json.dumps(record) + "\n")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
