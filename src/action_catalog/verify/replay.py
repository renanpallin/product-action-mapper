"""Replay harness: the only code (with the fresh-agent run) allowed to mark actions verified.

Two kinds of runs, both from nothing but the catalog and credentials:
  - read-only: every GET action that needs no params;
  - scenarios: data files (verification/scenarios/**/*.json) that chain actions, pass produced IDs
    forward, and always run their cleanup steps. Deletes only ever target objects the same
    run created.

Results go to an overlay (verification/overlay.json) that `catalog build` merges, and every
call is logged, scrubbed, to verification/replay/<run>.jsonl as evidence.
"""

from __future__ import annotations

import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from action_catalog.adapters import ProductAdapter
from action_catalog.core.models import Catalog, Status, Verification, fingerprint
from action_catalog.core.paths import paths
from action_catalog.discover.sanitize import Scrubber, account_identity
from action_catalog.runtime import executor

PAUSE_S = 0.25  # stay well under rate limits
VAR = re.compile(r"\$\{([^}]+)\}")
PLAN_GATE = re.compile(
    r"upgrade|enterprise|not eligible|plan|not (yet )?activated|not enabled|corporate|"
    r"only available",
    re.IGNORECASE,
)


def classify_failure(status: int, body: object) -> str:
    """plan_gated (the product says the account cannot use it), client_error, server_error."""
    text = json.dumps(body) if not isinstance(body, str) else body
    if status in (400, 402, 403) and PLAN_GATE.search(text):
        return "plan_gated"
    return "client_error" if 400 <= status < 500 else "server_error"


def jsonpath(data: Any, path: str) -> Any:
    """Minimal JSONPath: $.a.b[0].c"""
    cur = data
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", path.removeprefix("$")):
        if part.startswith("["):
            cur = cur[int(part[1:-1])] if isinstance(cur, list) else None
        else:
            cur = cur.get(part) if isinstance(cur, dict) else None
        if cur is None:
            return None
    return cur


def substitute(value: Any, env: dict[str, Any]) -> Any:
    if isinstance(value, dict):
        return {k: substitute(v, env) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute(v, env) for v in value]
    if isinstance(value, str):
        whole = VAR.fullmatch(value)
        if whole:
            return env[whole[1]]
        return VAR.sub(lambda m: str(env[m[1]]), value)
    return value


def _shape(v: Any, depth: int = 0) -> Any:
    if depth > 2:
        return type(v).__name__
    if isinstance(v, dict):
        return {k: _shape(x, depth + 1) for k, x in list(v.items())[:20]}
    if isinstance(v, list):
        return [_shape(v[0], depth + 1)] if v else []
    return type(v).__name__


class Run:
    def __init__(self, adapter: ProductAdapter, catalog: Catalog, label: str) -> None:
        self.adapter, self.catalog = adapter, catalog
        self.id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + f"-{label}"
        self.log_path = paths(adapter.name).replay_runs / f"{self.id}.jsonl"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.scrub = Scrubber(account_identity(adapter))
        self.results: dict[str, Verification] = {}
        self.fingerprints: dict[str, str] = {}

    def call(self, action_id: str, params: dict, context: str) -> executor.Result | None:
        action = self.catalog.get(action_id)
        if action is None:
            self._log({"action": action_id, "context": context, "error": "not in catalog"})
            return None
        try:
            result = executor.execute(self.adapter, action, params)
        except Exception as e:  # noqa: BLE001  (a failed call is a result, not a crash)
            self._record(action_id, False, context, f"{type(e).__name__}: {e}")
            return None
        time.sleep(PAUSE_S)
        note = None
        if not result.ok:
            kind = classify_failure(result.status, result.body)
            note = f"{kind}: HTTP {result.status}: {self.scrub.text(str(result.body)[:200])}"
        self._record(action_id, result.ok, context, note)
        self._log(
            {
                "action": action_id,
                "context": context,
                "status": result.status,
                "ok": result.ok,
                "method": result.request["method"],
                "url": self.scrub.url(result.request["url"]),
                "response_shape": _shape(result.body),
                "error": None if result.ok else self.scrub.text(str(result.body)[:300]),
            }
        )
        return result

    def _record(self, action_id: str, ok: bool, context: str, note: str | None) -> None:
        if action := self.catalog.get(action_id):
            self.fingerprints[action_id] = fingerprint(action)
        prev = self.results.get(action_id)
        if prev and prev.status == Status.replayed_ok and not ok:
            return  # one success is enough; a later failure in another context is logged only
        self.results[action_id] = Verification(
            status=Status.replayed_ok if ok else Status.replayed_failed,
            by="replay",
            at=datetime.now(UTC),
            evidence=[str(self.log_path)],
            note=f"{context}: {note}" if note else context,
        )

    def _log(self, record: dict) -> None:
        with self.log_path.open("a") as f:
            f.write(json.dumps({"ts": time.time(), **record}, default=str) + "\n")


def run_readonly(run: Run) -> None:
    for a in run.catalog.all():
        if a.request.method == "GET" and not a.params.get("required"):
            run.call(a.id, {}, "read-only sweep")


def run_scenario(run: Run, scenario: dict) -> bool:
    env: dict[str, Any] = {"run": run.id.lower().replace("-", "")[-10:]}
    name = scenario["name"]
    ok = True
    try:
        for step in scenario["steps"]:
            result = run.call(step["action"], substitute(step.get("params", {}), env), name)
            if result is None or not result.ok:
                ok = False
                break
            for var, path in step.get("save", {}).items():
                env[var] = jsonpath(result.body, path)
    finally:
        for step in scenario.get("cleanup", []):
            needed = VAR.findall(json.dumps(step.get("params", {})))
            if all(v in env for v in needed):  # only clean up what this run created
                run.call(step["action"], substitute(step.get("params", {}), env), f"{name} cleanup")
    return ok


def load_overlay(overlay: Path) -> dict[str, dict]:
    return json.loads(overlay.read_text()) if overlay.exists() else {}


def save_overlay(
    overlay: Path, results: dict[str, Verification], fingerprints: dict[str, str]
) -> None:
    """Merge results into the overlay. Each entry remembers the definition it verified."""
    merged = load_overlay(overlay)
    for action_id, v in results.items():
        fp = fingerprints.get(action_id)
        old = merged.get(action_id)
        same_definition = old is not None and old.get("fingerprint") == fp
        # for the same definition, one success outranks a later failure in another context
        ok = Status.replayed_ok
        if same_definition and old["status"] == ok and v.status != ok:
            continue
        merged[action_id] = {**v.model_dump(mode="json"), "fingerprint": fp}
    overlay.parent.mkdir(parents=True, exist_ok=True)
    overlay.write_text(json.dumps(dict(sorted(merged.items())), indent=1) + "\n")


def replay(
    adapter: ProductAdapter, catalog: Catalog, readonly: bool, scenarios: bool, only: str = "*"
) -> Run:
    run = Run(adapter, catalog, "replay")
    try:
        if readonly:
            run_readonly(run)
        if scenarios:
            for path in sorted(paths(adapter.name).scenarios.glob(f"**/{only}.json")):
                data = json.loads(path.read_text())
                if not isinstance(data, dict) or "steps" not in data:
                    continue  # agent task lists and the cleanup spec are not scenarios
                try:
                    run_scenario(run, data)
                except Exception as e:  # noqa: BLE001  (one broken scenario must not stop the run)
                    run._log({"scenario": path.name, "error": f"{type(e).__name__}: {e}"})
    finally:
        # partial results are still evidence
        save_overlay(paths(adapter.name).overlay, run.results, run.fingerprints)
    return run
