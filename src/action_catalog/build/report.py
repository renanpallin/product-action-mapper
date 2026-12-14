"""Generated reports: catalog/CATALOG.md (human index) and verification/report.md.

Both are derived from catalog.json, the replay logs, the agent-test reports and the
exploration evidence. Nothing in them is typed by hand.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from action_catalog.core.models import Action, Catalog
from action_catalog.core.paths import paths

STATUSES = ["documented", "observed", "replayed_ok", "replayed_failed"]


def _flags(a: Action) -> str:
    return " ".join(
        f for f, on in (("destructive", a.destructive), ("plan-gated", a.plan_gated)) if on
    )


def catalog_md(catalog: Catalog) -> str:
    lines = [
        f"# {catalog.product} action catalog",
        "",
        "Generated from `catalog.json`. Agents should use the MCP server or `catalog.json`.",
        "",
        f"- Documented (public API, API key): **{len(catalog.documented)}** actions",
        f"- Discovered (web app, session): **{len(catalog.discovered)}** actions",
        "",
    ]
    for title, actions in (("Discovered", catalog.discovered), ("Documented", catalog.documented)):
        lines += [f"## {title}", ""]
        by_domain: dict[str, list[Action]] = defaultdict(list)
        for a in actions:
            by_domain[a.domain].append(a)
        for domain in sorted(by_domain):
            lines += [
                f"### {domain}",
                "",
                "| Action | Name | Request | Status | Flags |",
                "|---|---|---|---|---|",
            ]
            for a in sorted(by_domain[domain], key=lambda x: x.id):
                path = a.request.url.split("://", 1)[-1]
                lines.append(
                    f"| `{a.id}` | {a.name} | `{a.request.method} {path}` | "
                    f"{a.verification.status} | {_flags(a)} |"
                )
            lines.append("")
    return "\n".join(lines)


def _status_table(catalog: Catalog) -> list[str]:
    lines = [
        "| Section | Domain | Actions | " + " | ".join(STATUSES) + " | Plan-gated |",
        "|---|---|---|" + "---|" * len(STATUSES) + "---|",
    ]
    for section, actions in (
        ("discovered", catalog.discovered),
        ("documented", catalog.documented),
    ):
        by_domain: dict[str, list[Action]] = defaultdict(list)
        for a in actions:
            by_domain[a.domain].append(a)
        for domain in sorted(by_domain):
            acts = by_domain[domain]
            c = Counter(a.verification.status for a in acts)
            lines.append(
                f"| {section} | {domain} | {len(acts)} | "
                + " | ".join(str(c.get(s, 0)) for s in STATUSES)
                + f" | {sum(a.plan_gated for a in acts)} |"
            )
        c = Counter(a.verification.status for a in actions)
        lines.append(
            f"| **{section}** | **all** | **{len(actions)}** | "
            + " | ".join(f"**{c.get(s, 0)}**" for s in STATUSES)
            + f" | **{sum(a.plan_gated for a in actions)}** |"
        )
    return lines


def _agent_section(product: str) -> list[str]:
    reports = sorted(paths(product).agent_runs.glob("*/report.json"))
    if not reports:
        return ["No fresh-agent run yet."]
    lines = [
        "Each task runs in a new `claude -p` session with no built-in tools and only the "
        "catalog MCP server. The harness checks every outcome by reading state back, "
        "not by trusting the agent.",
        "",
    ]
    for path in reports:
        tasks = json.loads(path.read_text())
        passed = sum(t["passed"] for t in tasks)
        lines += [
            f"**Run `{path.parent.name}`: {passed}/{len(tasks)} tasks passed.**",
            "",
            "| Task | Passed | Check | Calls (ok/total) | Actions used |",
            "|---|---|---|---|---|",
        ]
        for t in tasks:
            ok_calls = sum(1 for c in t["calls"] if c["ok"])
            used = ", ".join(sorted({f"`{c['action']}`" for c in t["calls"]}))
            lines.append(
                f"| {t['id']} | {'yes' if t['passed'] else 'no'} | {t['check_result']} "
                f"| {ok_calls}/{len(t['calls'])} | {used} |"
            )
        lines.append("")
    return lines


def _yes(value: object) -> str:
    return "yes" if value else "no"


def _exploration_section(product: str) -> list[str]:
    areas_path = paths(product).areas
    if not areas_path.exists():
        return ["No map yet."]
    areas = json.loads(areas_path.read_text())["areas"]
    lines = [
        "| Area | Plan-gated (map) | Explored | Flows performed | Blocked | Gated | Failed |",
        "|---|---|---|---|---|---|---|",
    ]
    for a in areas:
        rep = paths(product).explore_dir / f"{a['id']}.json"
        if not rep.exists():
            lines.append(f"| {a['id']} | {_yes(a.get('plan_gated'))} | no | | | | |")
            continue
        flows = json.loads(rep.read_text()).get("flows", [])
        c = Counter(f.get("status") for f in flows)
        kinds = ("performed", "blocked", "plan_gated", "failed")
        counts = " | ".join(str(c.get(k, 0)) for k in kinds)
        explored = "yes" if c.get("performed") else "no flow performed"
        lines.append(f"| {a['id']} | {_yes(a.get('plan_gated'))} | {explored} | {counts} |")
    return lines


def verification_md(catalog: Catalog) -> str:
    replays = sorted(paths(catalog.product).replay_runs.glob("*.jsonl"))
    calls = sum(len(p.read_text().splitlines()) for p in replays)
    return "\n".join(
        [
            f"# Verification report: {catalog.product}",
            "",
            "Status ladder: `documented` (spec only) < `observed` (seen in real traffic) < "
            "`replayed_ok` / `replayed_failed` (run for real by the replay harness or a fresh "
            "agent). Only those two runs can set `replayed_*`.",
            "",
            "## Status by domain",
            "",
            *_status_table(catalog),
            "",
            "## Fresh-agent run",
            "",
            *_agent_section(catalog.product),
            "",
            "## Replay harness",
            "",
            f"{len(replays)} run{'s' if len(replays) != 1 else ''}, {calls} calls. "
            "Logs: `verification/replay/`. "
            "Plan gates marked from the product's own refusals (such as 'plan not eligible') "
            "are flagged `plan_gated`.",
            "",
            "## Exploration coverage",
            "",
            *_exploration_section(catalog.product),
            "",
        ]
    )


def write_reports(catalog: Catalog) -> tuple[Path, Path]:
    p = paths(catalog.product)
    a = p.catalog_md
    a.write_text(catalog_md(catalog))
    b = p.report
    b.parent.mkdir(parents=True, exist_ok=True)
    b.write_text(verification_md(catalog))
    return a, b
