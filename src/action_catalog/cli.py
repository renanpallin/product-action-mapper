from __future__ import annotations

import json
import subprocess
from pathlib import Path

import httpx
import typer

from action_catalog.adapters import get_adapter
from action_catalog.auth import diagnose, session
from action_catalog.build import report
from action_catalog.core.credentials import MissingCredential
from action_catalog.core.models import Catalog
from action_catalog.core.paths import paths
from action_catalog.discover import capture, explore, group, sanitize, spec, synth
from action_catalog.runtime import executor, public_api
from action_catalog.verify import agent_test, cleanup, replay

app = typer.Typer(no_args_is_help=True, help="Discover and run a product's business actions.")
Product = typer.Option("brevo", "--product", "-p", help="Adapter name")


@app.command("smoke-api")
def smoke_api(product: str = Product) -> None:
    """Call one read-only public endpoint with the API key."""
    try:
        result = public_api.smoke(get_adapter(product))
    except MissingCredential as e:
        typer.echo(f"error: {e}")
        raise typer.Exit(2) from None
    typer.echo(f"public API ok: {result}")


@app.command()
def login(
    product: str = Product,
    auto: bool = typer.Option(False, help="Fill email, password and TOTP from the vault"),
) -> None:
    """Sign in once and save the session locally (gitignored)."""
    adapter = get_adapter(product)
    hint = "Signing in automatically" if auto else "Sign in there"
    typer.echo(f"A browser window will open. {hint}; it closes by itself.")
    path = session.manual_login(adapter, auto=auto)
    typer.echo(f"session saved to {path}; verifying after the window closed...")
    if session.ensure_session(adapter):
        typer.echo("verified: the saved session works without the browser")
        session.refresh_identity(adapter)
    else:
        typer.echo("NOT verified: the session died after the window closed")
        raise typer.Exit(1)


@app.command("check-session")
def check_session(product: str = Product) -> None:
    """Confirm the saved session is valid, over plain HTTP."""
    ok = session.ensure_session(get_adapter(product))
    typer.echo("session valid" if ok else "session missing or expired: run `catalog login`")
    raise typer.Exit(0 if ok else 1)


@app.command("fetch-spec")
def fetch_spec(product: str = Product) -> None:
    """Download the public API spec."""
    path, ops = spec.fetch_spec(get_adapter(product))
    typer.echo(f"spec saved to {path} ({ops} operations)")


@app.command("auth-diagnose")
def auth_diagnose_cmd(product: str = Product) -> None:
    """One human sign-in, then probes that show how the product's session behaves."""
    diagnose.run(get_adapter(product))


@app.command()
def broker(
    product: str = Product,
    label: str = typer.Option("explore", help="Log name"),
    worker: int = typer.Option(0, help="Worker number: CDP port 9333+N, own profile copy"),
) -> None:
    """Open the signed-in browser for explorer agents and record its API traffic."""
    capture.serve(get_adapter(product), label, worker)


@app.command()
def build(product: str = Product) -> None:
    """Build catalog/catalog.json from the spec and any discovered actions."""
    from collections import Counter

    from action_catalog.build.catalog import build_catalog

    catalog = build_catalog(get_adapter(product))
    for section in ("documented", "discovered"):
        actions = getattr(catalog, section)
        typer.echo(f"{section}: {len(actions)}")
        for domain, n in sorted(Counter(a.domain for a in actions).items()):
            typer.echo(f"  {domain}: {n}")
    typer.echo(f"wrote {paths(product).catalog} and {paths(product).schema}")


Model = typer.Option("sonnet", help="Model for explorer agents")
Budget = typer.Option(5.0, help="Max USD per explorer run")


@app.command("map")
def map_cmd(product: str = Product, model: str = Model, budget: float = Budget) -> None:
    """An agent walks the app's navigation and writes discovery/areas.json."""
    typer.echo(f"areas saved to {explore.map_product(get_adapter(product), model, budget)}")


@app.command("explore")
def explore_cmd(
    area: str, product: str = Product, model: str = Model, budget: float = Budget
) -> None:
    """An agent exercises every action in one area while the broker records traffic."""
    out = explore.explore_area(get_adapter(product), area, model, budget)
    typer.echo(f"area report saved to {out}")


@app.command("sanitize")
def sanitize_cmd(product: str = Product) -> None:
    """Scrub every raw capture into discovery/traces/ (safe to commit)."""
    adapter = get_adapter(product)
    p = paths(adapter.name)
    out_dir = p.traces
    identity = sanitize.account_identity(adapter)
    if not identity:
        typer.echo("no account identity yet: run `catalog refresh-identity` first")
        raise typer.Exit(1)
    raws = [r for r in sorted(capture.raw_dir(adapter).glob("*.jsonl")) if "-agent-" not in r.name]
    identity |= sanitize.learn_identity(raws)
    session.save_identity(adapter, identity)  # scan-secrets watches every learned value too
    for raw in raws:
        typer.echo(f"  {sanitize.sanitize_file(raw, out_dir, identity)}")
    # agent-written reports are evidence too, and agents quote what they saw on screen
    for report_file in [p.areas, *sorted(p.explore_dir.glob("*.json"))]:
        if report_file.exists():
            sanitize.scrub_json_file(report_file, identity)


@app.command("scan-secrets")
def scan_secrets_cmd(product: str = Product) -> None:
    """Fail if any file git would commit contains a real secret value."""
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    hits = sanitize.scan_for_secrets(get_adapter(product), [Path(p) for p in listed])
    for hit in hits:
        typer.echo(f"LEAK {hit}")
    typer.echo(f"scanned {len(listed)} files, {len(hits)} leaks")
    raise typer.Exit(1 if hits else 0)


def load_catalog(product: str) -> Catalog:
    return Catalog.model_validate_json(paths(product).catalog.read_text())


@app.command("list")
def list_cmd(
    query: str = typer.Argument("", help="Filter by text in id or name"),
    product: str = Product,
) -> None:
    """List catalog actions: id, status, auth, name."""
    for a in load_catalog(product).all():
        if query.lower() in f"{a.id} {a.name}".lower():
            flag = " DESTRUCTIVE" if a.destructive else ""
            typer.echo(f"{a.id:<60} {a.verification.status:<15} {a.auth:<8} {a.name}{flag}")


@app.command("run")
def run_cmd(
    action_id: str,
    params: str = typer.Option("{}", "--params", help="JSON object of params"),
    product: str = Product,
    allow_destructive: bool = typer.Option(False, help="Required for sends, deletes, payments"),
) -> None:
    """Run one action and print the result as JSON."""
    action = load_catalog(product).get(action_id)
    if action is None:
        raise typer.BadParameter(f"unknown action {action_id!r}")
    if action.destructive and not allow_destructive:
        typer.echo(f"{action_id} is destructive: pass --allow-destructive to run it")
        raise typer.Exit(2)
    try:
        result = executor.execute(get_adapter(product), action, json.loads(params))
    except (executor.ParamError, MissingCredential, RuntimeError, httpx.HTTPError) as e:
        typer.echo(f"error: {e}")
        raise typer.Exit(2) from None
    typer.echo(json.dumps(result.to_dict(), indent=2, default=str)[:4000])
    raise typer.Exit(0 if result.ok else 1)


@app.command("group")
def group_cmd(
    product: str = Product,
    include: list[str] = typer.Option(None, help="Only traces matching these globs"),
) -> None:
    """Group sanitized traces into endpoints with their evidence (input for synthesis)."""
    typer.echo(f"endpoints saved to {group.build_endpoints(product, include)}")


@app.command("refresh-identity")
def refresh_identity_cmd(product: str = Product) -> None:
    """Record the account owner's personal values locally, so sanitize can remove them."""
    n = session.refresh_identity(get_adapter(product))
    typer.echo(f"recorded {n} identity values in .auth/ (gitignored)")


@app.command("replay")
def replay_cmd(
    product: str = Product,
    readonly: bool = typer.Option(True, help="GET actions that need no params"),
    scenarios: bool = typer.Option(True, help="Lifecycle scenarios in verification/scenarios/"),
    only: str = typer.Option("*", help="Scenario file glob, without .json"),
) -> None:
    """Run actions for real and record which ones work (the reliability proof)."""
    run = replay.replay(get_adapter(product), load_catalog(product), readonly, scenarios, only)
    ok = sum(1 for v in run.results.values() if v.status == "replayed_ok")
    typer.echo(f"{ok}/{len(run.results)} actions ok; evidence: {run.log_path}")


@app.command("agent-test")
def agent_test_cmd(
    product: str = Product,
    model: str = typer.Option("sonnet", help="Model for the fresh agent"),
    budget: float = typer.Option(2.0, help="Max USD per task"),
    tasks_file: str = typer.Option("public", help="Task file in verification/agent_tasks/"),
) -> None:
    """Fresh agents, MCP only, plain-language tasks; outcomes checked by reading state back."""
    tasks = paths(product).agent_tasks / f"{tasks_file}.json"
    out = agent_test.run(get_adapter(product), load_catalog(product), tasks, model, budget)
    typer.echo(f"report: {out / 'report.json'}")


@app.command("report")
def report_cmd(product: str = Product) -> None:
    """Regenerate catalog/CATALOG.md and verification/report.md from the data."""
    for path in report.write_reports(load_catalog(product)):
        typer.echo(f"wrote {path}")


@app.command("synth-prepare")
def synth_prepare_cmd(product: str = Product) -> None:
    """Split endpoints into batches for the LLM synthesis workers."""
    for p in synth.prepare(product, load_catalog(product)):
        typer.echo(f"  {p}")


@app.command("synth-merge")
def synth_merge_cmd(product: str = Product) -> None:
    """Validate the workers' output and write discovery/discovered.json."""
    n, errors, rejected = synth.merge(product, load_catalog(product))
    for e in errors:
        typer.echo(f"INVALID {e}")
    typer.echo(f"{n} discovered actions, {rejected} endpoints rejected, {len(errors)} invalid")


@app.command("explore-all")
def explore_all_cmd(
    product: str = Product,
    workers: int = typer.Option(7, help="Parallel workers (each: own browser and agent)"),
    model: str = Model,
    budget: float = typer.Option(1.5, help="Max USD per area"),
    gated_budget: float = typer.Option(0.5, help="Max USD per plan-gated area"),
    max_flows: int = typer.Option(20, help="Flows per area (0 = until covered)"),
    redo: bool = typer.Option(False, help="Re-explore areas that already have a report"),
) -> None:
    """Explore every mapped area in parallel; skips areas already explored."""
    done = explore.explore_all(
        get_adapter(product), workers, model, budget, gated_budget, max_flows, redo
    )
    typer.echo(f"explored {len(done)} areas: {', '.join(done)}")


@app.command("synth-validate")
def synth_validate_cmd(path: Path, product: str = Product) -> None:
    """Validate one synthesis output file; exit 1 with the errors if it would not merge."""
    errors = synth.validate_file(path, load_catalog(product))
    for e in errors:
        typer.echo(f"INVALID {e}")
    typer.echo(f"{len(errors)} errors")
    raise typer.Exit(1 if errors else 0)


@app.command("synth-repair")
def synth_repair_cmd(product: str = Product) -> None:
    """Collect discovered actions that failed replay, with the API's error, for a fix pass."""
    path = synth.prepare_repair(product, load_catalog(product))
    typer.echo(f"repair input: {path}" if path else "nothing to repair")


@app.command("agent-record")
def agent_record_cmd(report: Path, product: str = Product) -> None:
    """Re-record a saved fresh-agent report into the verification overlay."""
    tasks = json.loads(report.read_text())
    agent_test._record(tasks, report.parent, load_catalog(product), paths(product).overlay)
    typer.echo(f"recorded {sum(t['passed'] for t in tasks)} passed tasks from {report}")


@app.command("cleanup")
def cleanup_cmd(
    product: str = Product,
    yes: bool = typer.Option(False, "--yes", help="Delete them (default: only list)"),
) -> None:
    """List objects our runs left behind (test name prefix only); --yes deletes them."""
    adapter, catalog = get_adapter(product), load_catalog(product)
    leftovers = cleanup.find_leftovers(adapter, catalog)
    for x in leftovers:
        typer.echo(f"  {x['name']}: {x['label_value']} (id {x['id_value']})")
    if yes and leftovers:
        typer.echo(f"deleted {cleanup.delete(adapter, catalog, leftovers)}/{len(leftovers)}")
    else:
        typer.echo(f"{len(leftovers)} leftovers (dry run)")


if __name__ == "__main__":
    app()
