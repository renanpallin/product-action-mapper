"""Explorer runs: headless Claude Code agents drive the brokers' browsers, in parallel.

Each run is `claude -p` with only the Playwright MCP server, attached over CDP to one
capture broker. Parallel runs use separate workers: worker N has its own broker, CDP port
(9333+N), copy of the signed-in profile, and capture log, so traffic and `FLOW:` lines from
different areas never mix. Every agent's event stream is saved with arrival timestamps.
"""

from __future__ import annotations

import json
import queue
import re
import signal
import subprocess
import sys
import threading
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from action_catalog.adapters import ProductAdapter
from action_catalog.core.paths import PROMPTS, paths
from action_catalog.discover.capture import raw_dir, worker_port

BLOCKED_TOOLS = ["mcp__playwright__browser_close", "mcp__playwright__browser_install"]


def _mcp_config(adapter: ProductAdapter, worker: int) -> Path:
    config = {
        "mcpServers": {
            "playwright": {
                "type": "stdio",
                "command": "npx",
                "args": [
                    "-y",
                    "@playwright/mcp@latest",
                    "--cdp-endpoint",
                    f"http://localhost:{worker_port(worker)}",
                    "--output-dir",
                    str(_workdir(adapter, worker)),
                ],
            }
        }
    }
    path = (raw_dir(adapter) / f"mcp-explorer-w{worker}.json").resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2))
    return path


def _workdir(adapter: ProductAdapter, worker: int) -> Path:
    """Explorers run here (gitignored), so files they write never land in the repo."""
    path = (raw_dir(adapter) / "mcp-output" / f"w{worker}").resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


def broker_running(worker: int = 0) -> bool:
    try:
        url = f"http://localhost:{worker_port(worker)}/json/version"
        return httpx.get(url, timeout=3).is_success
    except httpx.HTTPError:
        return False


def last_json_block(text: str) -> dict | None:
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    for block in reversed(blocks):
        try:
            return json.loads(block)
        except json.JSONDecodeError:
            continue
    return None


def _texts(event: dict) -> list[str]:
    if event.get("type") != "assistant":
        return []
    content = event.get("message", {}).get("content", [])
    return [c.get("text", "") for c in content if c.get("type") == "text"]


def run_agent(
    adapter: ProductAdapter,
    prompt: str,
    label: str,
    model: str,
    budget_usd: float,
    worker: int = 0,
) -> tuple[Path, dict | None]:
    """Run one explorer on one worker. Returns the transcript path and its final report."""
    if not broker_running(worker):
        raise RuntimeError(f"Broker for worker {worker} not running (`catalog broker`).")
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    transcript = raw_dir(adapter) / f"{stamp}-agent-{label}-w{worker}.jsonl"
    cmd = [
        "claude",
        "-p",
        prompt,
        "--model",
        model,
        "--mcp-config",
        str(_mcp_config(adapter, worker)),
        "--strict-mcp-config",
        "--allowedTools",
        "mcp__playwright",
        "--disallowedTools",
        *BLOCKED_TOOLS,
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-budget-usd",
        str(budget_usd),
    ]
    final_text = ""
    with (
        transcript.open("w") as out,
        subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=_workdir(adapter, worker),
        ) as proc,
    ):
        assert proc.stdout is not None
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                event = {"type": "raw", "text": line.rstrip()}
            out.write(json.dumps({"ts": time.time(), "event": event}) + "\n")
            out.flush()
            for text in _texts(event):
                for flow in re.findall(r"FLOW:\s*(.+)", text):
                    print(f"  [w{worker} {label}] FLOW: {flow.strip()}", flush=True)
            if event.get("type") == "result":
                final_text = event.get("result") or ""
    return transcript, last_json_block(final_text)


def map_product(adapter: ProductAdapter, model: str, budget_usd: float) -> Path:
    prompt = (
        (PROMPTS / "map_product.md")
        .read_text()
        .format(product=adapter.name, app_url=adapter.app_url)
    )
    _, report = run_agent(adapter, prompt, "map", model, budget_usd)
    if not report or "areas" not in report:
        raise RuntimeError("Map agent returned no areas JSON; see its transcript.")
    out = paths(adapter.name).areas
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    return out


def load_areas(adapter: ProductAdapter) -> list[dict]:
    return json.loads(paths(adapter.name).areas.read_text())["areas"]


def report_path(adapter: ProductAdapter, area_id: str) -> Path:
    return paths(adapter.name).explore_dir / f"{area_id}.json"


def explore_area(
    adapter: ProductAdapter,
    area_id: str,
    model: str,
    budget_usd: float,
    worker: int = 0,
    max_flows: int = 0,
) -> Path:
    area = next((a for a in load_areas(adapter) if a["id"] == area_id), None)
    if area is None:
        raise ValueError(f"Unknown area {area_id!r}")
    scope = (
        f"Stop after about {max_flows} flows. Spend them on the area's main objects first "
        "(create, edit, delete, then the rest)."
        if max_flows
        else "Stop when the area is covered."
    )
    prompt = (
        (PROMPTS / "explore_area.md")
        .read_text()
        .format(
            product=adapter.name,
            area_id=area["id"],
            area_name=area["name"],
            entry_url=area["entry_url"],
            notes=area.get("notes", ""),
            scope=scope,
        )
    )
    _, report = run_agent(adapter, prompt, area_id, model, budget_usd, worker)
    out = report_path(adapter, area_id)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report or {"area": area_id, "error": "no report"}, indent=2))
    return out


def _start_broker(adapter: ProductAdapter, worker: int) -> subprocess.Popen:
    log = (raw_dir(adapter) / f"broker-w{worker}.log").open("w")
    cmd = [
        sys.executable,
        "-m",
        "action_catalog.cli",
        "broker",
        "--product",
        adapter.name,
        "--worker",
        str(worker),
        "--label",
        "parallel",
    ]
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    for _ in range(90):
        if broker_running(worker):
            return proc
        if proc.poll() is not None:
            raise RuntimeError(f"broker w{worker} exited; see broker-w{worker}.log")
        time.sleep(1)
    proc.terminate()
    raise RuntimeError(f"broker w{worker} did not come up")


def explore_all(
    adapter: ProductAdapter,
    workers: int,
    model: str,
    budget_usd: float,
    gated_budget_usd: float,
    max_flows: int,
    redo: bool = False,
) -> list[str]:
    """Explore every mapped area with N parallel workers. Returns the areas done."""
    areas = [a for a in load_areas(adapter) if redo or not report_path(adapter, a["id"]).exists()]
    areas.sort(key=lambda a: a.get("plan_gated", False))  # gated areas last, they are short
    todo: queue.Queue = queue.Queue()
    for a in areas:
        todo.put(a)
    done: list[str] = []
    lock = threading.Lock()

    def work(worker: int) -> None:
        broker = _start_broker(adapter, worker)
        try:
            while True:
                try:
                    area = todo.get_nowait()
                except queue.Empty:
                    return
                gated = area.get("plan_gated", False)
                budget = gated_budget_usd if gated else budget_usd
                print(f"[w{worker}] start {area['id']} (budget ${budget})", flush=True)
                try:
                    explore_area(
                        adapter,
                        area["id"],
                        model,
                        budget,
                        worker,
                        max_flows=5 if gated else max_flows,
                    )
                    with lock:
                        done.append(area["id"])
                    print(f"[w{worker}] done {area['id']}", flush=True)
                except Exception as e:  # noqa: BLE001  (one area failing must not stop others)
                    print(f"[w{worker}] FAILED {area['id']}: {e}", flush=True)
        finally:
            broker.send_signal(signal.SIGTERM)
            broker.wait(timeout=30)

    # Workers start at 1: worker 0 keeps the base profile free for `catalog login`.
    threads = [threading.Thread(target=work, args=(w,)) for w in range(1, workers + 1)]
    for t in threads:
        t.start()
        time.sleep(3)  # stagger browser launches
    for t in threads:
        t.join()
    return done
