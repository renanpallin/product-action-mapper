"""Fresh-agent test: can an agent that never saw discovery use the catalog?

Each task runs in its own `claude -p` session, started in an empty temp directory, with no
built-in tools and only the catalog MCP server. The agent never sees credentials. After the
agent finishes, the harness checks the outcome itself by reading state back through the
executor: an agent saying it succeeded is not evidence.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from action_catalog.adapters import ProductAdapter
from action_catalog.core.models import Catalog, Status, Verification, fingerprint
from action_catalog.core.paths import paths
from action_catalog.runtime import executor
from action_catalog.verify.replay import jsonpath, save_overlay

REPO = Path(__file__).resolve().parents[3]


def _mcp_config(log_path: Path, workdir: Path) -> Path:
    config = {
        "mcpServers": {
            "catalog": {
                "type": "stdio",
                "command": "uv",
                "args": ["run", "--directory", str(REPO), "catalog-mcp"],
                "env": {"CATALOG_AGENT_LOG": str(log_path)},
            }
        }
    }
    path = workdir / "mcp.json"
    path.write_text(json.dumps(config))
    return path


def run_task(task: str, log_path: Path, model: str, budget: float) -> dict:
    workdir = Path(tempfile.mkdtemp(prefix="fresh-agent-"))
    cmd = [
        "claude",
        "-p",
        task,
        "--model",
        model,
        "--mcp-config",
        str(_mcp_config(log_path, workdir)),
        "--strict-mcp-config",
        "--tools",
        "",
        "--allowedTools",
        "mcp__catalog",
        "--output-format",
        "json",
        "--max-budget-usd",
        str(budget),
        "--no-session-persistence",
    ]
    started = time.time()
    proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=900)
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        out = {"result": proc.stdout[-2000:], "is_error": True}
    return {
        "answer": out.get("result", ""),
        "error": out.get("is_error", False),
        "cost_usd": out.get("total_cost_usd"),
        "turns": out.get("num_turns"),
        "seconds": round(time.time() - started),
    }


def check(adapter: ProductAdapter, catalog: Catalog, spec: dict, answer: str) -> tuple[bool, str]:
    """Independent check of the outcome, run by the harness, not the agent."""
    action = catalog.get(spec["action"])
    result = executor.execute(adapter, action, spec.get("params", {}))
    if not result.ok:
        return spec.get("expect_absent", False), f"check call HTTP {result.status}"
    text = json.dumps(result.body)
    if "contains" in spec:
        found = spec["contains"] in text
        ok = not found if spec.get("expect_absent") else found
        return ok, f"{spec['contains']!r} {'found' if found else 'not found'} in {action.id}"
    if "answer_equals_path" in spec:
        expected = jsonpath(result.body, spec["answer_equals_path"])
        return str(expected) in answer, f"expected {expected} in the agent's answer"
    return True, "check call succeeded"


def run(
    adapter: ProductAdapter, catalog: Catalog, tasks_path: Path, model: str, budget: float
) -> Path:
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    tag = run_id[-7:-1].lower()
    out_dir = paths(adapter.name).agent_runs / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = (out_dir / "calls.jsonl").resolve()
    tasks = json.loads(tasks_path.read_text().replace("{run}", tag))
    report = []
    for t in tasks:
        print(f"  task {t['id']}: {t['task'][:80]}", flush=True)
        before = len(log_path.read_text().splitlines()) if log_path.exists() else 0
        outcome = run_task(t["task"], log_path, model, budget)
        calls = (
            [json.loads(x) for x in log_path.read_text().splitlines()[before:]]
            if log_path.exists()
            else []
        )
        try:
            ok, why = check(adapter, catalog, t["check"], outcome["answer"])
        except Exception as e:  # noqa: BLE001  (a broken check fails the task, not the run)
            ok, why = False, f"check could not run: {type(e).__name__}: {e}"
        report.append({**t, **outcome, "calls": calls, "passed": ok, "check_result": why})
        print(f"    {'PASS' if ok else 'FAIL'} ({why}); {len(calls)} calls", flush=True)
        (out_dir / "report.json").write_text(json.dumps(report, indent=1))  # after every task
    _record(report, out_dir, catalog, paths(adapter.name).overlay)
    return out_dir


def _record(report: list[dict], out_dir: Path, catalog: Catalog, overlay: Path) -> None:
    """Actions a fresh agent ran successfully, inside a task whose outcome was verified."""
    results: dict[str, Verification] = {}
    fps: dict[str, str] = {}
    for t in report:
        if not t["passed"]:
            continue
        for c in t["calls"]:
            if c["ok"]:
                results[c["action"]] = Verification(
                    status=Status.replayed_ok,
                    by="fresh_agent",
                    at=datetime.now(UTC),
                    evidence=[str(out_dir / "report.json")],
                    note=f"task {t['id']}: {t['task']}",
                )
                if action := catalog.get(c["action"]):
                    fps[c["action"]] = fingerprint(action)
    save_overlay(overlay, results, fps)
