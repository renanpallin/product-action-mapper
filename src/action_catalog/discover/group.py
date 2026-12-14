"""Group sanitized captures into endpoints, the input for LLM action synthesis.

Deterministic: URL paths are templated (IDs become {{params}}), samples are merged per
(method, host, path template), and each endpoint gets its evidence: the UI pages it was
called from and the explorer's `FLOW:` lines that preceded it in time.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

from action_catalog.core.paths import paths
from action_catalog.discover.capture import STATIC_PATH

ID_SEGMENT = re.compile(
    r"^(\d+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{16,}"
    r"|[A-Za-z0-9_-]{20,}|<[\w-]+>)$",  # <...> = a value the sanitizer replaced
    re.IGNORECASE,
)
FLOW_WINDOW_S = 45  # a request belongs to the most recent FLOW line within this window
WORKER = re.compile(r"-w(\d+)\.jsonl$")


def worker_of(path: Path) -> str | None:
    """Parallel runs tag files with -wN; flows only match traffic from the same worker."""
    m = WORKER.search(path.name)
    return m[1] if m else None


def _singular(word: str) -> str:
    word = re.sub(r"[^a-zA-Z]", "", word)
    if word.endswith("ies"):
        return word[:-3] + "y"
    return word[:-1] if word.endswith("s") and not word.endswith("ss") else word


def template_path(path: str) -> tuple[str, list[str]]:
    """'/lists/12/contacts' -> ('/lists/{{listId}}/contacts', ['listId'])."""
    out, params, prev = [], [], "item"
    for seg in path.split("/"):
        if seg and ID_SEGMENT.match(seg):
            name = f"{_singular(prev) or 'item'}Id"
            while name in params:
                name += "_2"
            params.append(name)
            out.append("{{" + name + "}}")
        else:
            out.append(seg)
            if seg:
                prev = seg
    return "/".join(out), params


def _shape(value: Any, depth: int = 0) -> Any:
    """Keys and types only, so response shapes stay small."""
    if depth > 2:
        return type(value).__name__
    if isinstance(value, dict):
        return {k: _shape(v, depth + 1) for k, v in list(value.items())[:25]}
    if isinstance(value, list):
        return [_shape(value[0], depth + 1)] if value else []
    return type(value).__name__


def load_flows(transcripts: list[Path]) -> list[tuple[float, str, str, str | None]]:
    """(ts, area, flow text, worker) from explorer transcripts, sorted by time."""
    flows = []
    for path in transcripts:
        worker = worker_of(path)
        area = re.sub(r"-w\d+$", "", path.stem.split("-agent-", 1)[-1])
        for line in path.read_text().splitlines():
            rec = json.loads(line)
            event = rec["event"]
            if event.get("type") != "assistant":
                continue
            for c in event.get("message", {}).get("content", []):
                if c.get("type") == "text":
                    for flow in re.findall(r"FLOW:\s*(.+)", c["text"]):
                        flows.append((rec["ts"], area, flow.strip(), worker))
    return sorted(flows)


def _flow_for(ts: float, flows: list, worker: str | None) -> str | None:
    best = None
    for fts, area, text, fworker in flows:
        if fts > ts:
            break
        if fworker == worker and ts - fts <= FLOW_WINDOW_S:
            best = f"{area}: {text}"
    return best


def group(traces: list[Path], flows: list) -> list[dict]:
    groups: dict[tuple, dict] = {}
    for trace in traces:
        worker = worker_of(trace)
        for line in trace.read_text().splitlines():
            r = json.loads(line)
            url = urlsplit(r["url"])
            if STATIC_PATH.search(url.path):
                continue  # static assets fetched by the app, not API calls
            tpl, params = template_path(url.path)
            key = (r["method"], url.hostname, tpl)
            g = groups.setdefault(
                key,
                {
                    "method": r["method"],
                    "host": url.hostname,
                    "path": tpl,
                    "path_params": params,
                    "count": 0,
                    "statuses": defaultdict(int),
                    "query_keys": set(),
                    "query_samples": [],
                    "body_samples": [],
                    "response_shapes": [],
                    "pages": set(),
                    "flows": set(),
                    "blocked": None,
                    "evidence": set(),
                },
            )
            g["count"] += 1
            g["statuses"][str(r.get("status"))] += 1
            query = dict(parse_qsl(url.query))
            g["query_keys"].update(query)
            if query and query not in g["query_samples"] and len(g["query_samples"]) < 3:
                g["query_samples"].append(query)  # values matter: some params are required
            if r.get("request_body") is not None and len(g["body_samples"]) < 3:
                if r["request_body"] not in g["body_samples"]:
                    g["body_samples"].append(r["request_body"])
            if r.get("response_body") is not None and len(g["response_shapes"]) < 2:
                shape = _shape(r["response_body"])
                if shape not in g["response_shapes"]:
                    g["response_shapes"].append(shape)
            if r.get("page"):
                g["pages"].add(urlsplit(r["page"]).path)
            if flow := _flow_for(r["ts"], flows, worker):
                g["flows"].add(flow)
            if r.get("blocked"):
                g["blocked"] = r["blocked"]
            g["evidence"].add(str(trace))
    out = []
    for g in groups.values():
        for k in ("query_keys", "pages", "flows", "evidence"):
            g[k] = sorted(g[k])
        g["statuses"] = dict(g["statuses"])
        out.append(g)
    return sorted(out, key=lambda g: (g["host"], g["path"], g["method"]))


def build_endpoints(product: str, include: list[str] | None = None) -> Path:
    """Group traces (optionally only those matching `include` globs) into endpoints."""
    p = paths(product)
    patterns = include or ["*.jsonl"]
    traces = sorted({t for pat in patterns for t in p.traces.glob(pat)})
    transcripts = sorted(p.raw.glob("*-agent-*.jsonl"))
    flows_out = p.flows
    if not transcripts and flows_out.exists():
        # a fresh clone has no raw transcripts (gitignored): reuse the tracked flows
        flows = [
            (r["ts"], r["area"], r["flow"], r["worker"])
            for r in map(json.loads, flows_out.read_text().splitlines())
        ]
    else:
        flows = load_flows(transcripts)
    flows_out.write_text(
        "".join(
            json.dumps({"ts": ts, "area": a, "flow": f, "worker": w}) + "\n"
            for ts, a, f, w in flows
        )
    )
    endpoints = group(traces, flows)
    out = p.endpoints
    out.write_text(json.dumps(endpoints, indent=1))
    return out
