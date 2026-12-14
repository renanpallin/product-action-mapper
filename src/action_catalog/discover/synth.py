"""Action synthesis plumbing around the LLM step.

`prepare` splits endpoints into batches (with the documented index, for `same_as`), so that
LLM workers following the synthesize prompt can each handle one batch.
`merge` validates what the workers returned and writes discovery/discovered.json. Anything
that fails validation is reported, never silently dropped or "fixed".
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from pydantic import ValidationError

from action_catalog.core.models import Action, Auth, Catalog, Status
from action_catalog.core.paths import PROMPTS, paths

SAMPLE_CHARS = 1500


def synth_dir(product: str) -> Path:
    return paths(product).synthesis


def _trim(value: object) -> object:
    text = json.dumps(value)
    return value if len(text) <= SAMPLE_CHARS else text[:SAMPLE_CHARS] + "...(truncated)"


def _key(method: str, host: str, path: str) -> str:
    return f"{method} {host}{path}"


def already_handled(product: str) -> set[str]:
    """Endpoint keys earlier waves turned into actions or rejected."""
    done = set()
    for path in synth_dir(product).glob("out-*.json"):
        data = json.loads(path.read_text())
        for a in data.get("actions", []):
            ref = a.get("source", {}).get("ref", "")
            done.add(ref.replace("https://", ""))
        for r in data.get("rejected", []):
            done.add(r.get("endpoint", "").replace("https://", ""))
    return {re.sub(r"\s+", " ", d.replace(" /", " ")).strip() for d in done}


def prepare(product: str, catalog: Catalog, size: int = 35) -> list[Path]:
    """Batch the endpoints no earlier wave handled, so synthesis can run in waves."""
    endpoints = json.loads(paths(product).endpoints.read_text())
    handled = already_handled(product)

    def handled_key(e: dict) -> bool:
        k = _key(e["method"], e["host"], e["path"])
        return k in handled or f"{e['method']} {e['host']} {e['path']}" in handled

    endpoints = [e for e in endpoints if not handled_key(e)]
    index = [f"{a.id} {a.request.method} {a.request.url}" for a in catalog.documented]
    out = synth_dir(product)
    out.mkdir(parents=True, exist_ok=True)
    # count waves from the tracked outputs too, so a fresh clone never overwrites them
    done = [*out.glob("batch-*.json"), *out.glob("out-[0-9]*.json")]
    wave = len({p.name.split("-")[1] for p in done})
    template = (PROMPTS / "synthesize.md").read_text()
    (out / "prompt.md").write_text(template.format(product=product))
    prefix = f"batch-{wave:02d}"
    for e in endpoints:
        e["body_samples"] = [_trim(b) for b in e["body_samples"]]
        e["response_shapes"] = [_trim(s) for s in e["response_shapes"]]
    written = []
    for i in range(0, len(endpoints), size):
        path = out / f"{prefix}-{i // size:02d}.json"
        path.write_text(
            json.dumps({"endpoints": endpoints[i : i + size], "documented_index": index}, indent=1)
        )
        written.append(path)
    return written


def problems(
    action: Action, documented_ids: set[str], produces: dict[str, set[str]] | None = None
) -> list[str]:
    """Checks the schema cannot express."""
    found = []
    for param, ref in action.consumes.items():
        target, _, output = ref.rpartition(".")
        if produces is not None and target in produces and output not in produces[target]:
            found.append(f"consumes {param!r} from {ref!r}, but {target} does not produce it")
        elif produces is not None and target not in produces and target not in documented_ids:
            found.append(f"consumes {param!r} from unknown action {target!r}")
    req = json.dumps([action.request.url, action.request.query, action.request.body])
    props = set(action.params.get("properties", {}))
    for name in set(re.findall(r"\{\{\s*([^{}]+?)\s*\}\}", req)):
        if name not in props:
            found.append(f"placeholder {{{{{name}}}}} has no param")
    for r in action.params.get("required", []):
        if r not in props:
            found.append(f"required {r!r} is not a property")
    if action.auth != Auth.session:
        found.append("discovered actions must use session auth")
    if action.verification.status != Status.observed:
        found.append("synthesis may only claim 'observed'")
    if action.same_as and action.same_as not in documented_ids:
        found.append(f"same_as {action.same_as!r} is not a documented action")
    for h in action.request.headers:
        if re.search(r"cookie|token|auth|csrf|session", h, re.I):
            found.append(f"header {h!r} looks like a credential")
    return found


def prepare_repair(product: str, catalog: Catalog) -> Path | None:
    """Discovered actions that failed replay with a client error, plus the evidence to fix
    them: the real API error and the endpoint group (with query value samples)."""
    endpoints = json.loads(paths(product).endpoints.read_text())
    by_key = {_key(e["method"], e["host"], e["path"]): e for e in endpoints}
    items = []
    for a in catalog.discovered:
        note = a.verification.note or ""
        if a.verification.status == Status.replayed_failed and "client_error" in note:
            ref = a.source.ref.replace("https://", "")
            method, _, rest = ref.partition(" ")
            key = (
                _key(method, *rest.split("/", 1)[0:1], "/" + rest.split("/", 1)[-1])
                if "/" in rest
                else ref
            )
            items.append(
                {
                    "action": a.model_dump(mode="json"),
                    "replay_error": note,
                    "endpoint": by_key.get(key),
                }
            )
    if not items:
        return None
    path = synth_dir(product) / "repair-input.json"
    path.write_text(json.dumps(items, indent=1))
    return path


def merge(product: str, catalog: Catalog) -> tuple[int, list[str], int]:
    documented_ids = {a.id for a in catalog.documented}
    actions: dict[str, Action] = {}
    rejected, errors = [], []
    outputs = sorted(synth_dir(product).glob("out-*.json"))
    # repair outputs go last and may replace an action with the same id
    outputs = [p for p in outputs if "repair" not in p.name] + [
        p for p in outputs if "repair" in p.name
    ]
    for path in outputs:
        data = json.loads(path.read_text())
        repair = "repair" in path.name
        rejected += data.get("rejected", [])
        for raw in data.get("actions", []):
            try:
                action = Action.model_validate(raw)
            except ValidationError as e:
                errors.append(f"{path.name} {raw.get('id')}: {e.errors()[0]['msg']}")
                continue
            if issues := problems(action, documented_ids):
                errors.append(f"{path.name} {action.id}: " + "; ".join(issues))
                continue
            if action.id in actions and not repair:
                errors.append(f"{path.name} {action.id}: duplicate id, kept the first")
                continue
            actions[action.id] = action
    out = paths(product).discovered
    out.write_text(json.dumps([a.model_dump(mode="json") for a in actions.values()], indent=1))
    rej = paths(product).rejected
    rej.write_text(json.dumps(rejected, indent=1))
    return len(actions), errors, len(rejected)


def validate_file(path: Path, catalog: Catalog) -> list[str]:
    """Errors in one worker's output file; empty means it will merge cleanly."""
    documented_ids = {a.id for a in catalog.documented}
    produces = {a.id: set(a.produces) for a in catalog.all()}
    for other in path.parent.glob("out-*.json"):
        if other.resolve() != path.resolve():  # links across workers' files are fine
            for r in json.loads(other.read_text()).get("actions", []):
                produces[r.get("id")] = set(r.get("produces", {}))
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        return [f"not valid JSON: {e}"]
    errors, seen = [], set()
    for raw in data.get("actions", []):
        try:
            action = Action.model_validate(raw)
        except ValidationError as e:
            errors += [f"{raw.get('id')}: {err['loc']} {err['msg']}" for err in e.errors()[:3]]
            continue
        local = {
            **produces,
            **{r.get("id"): set(r.get("produces", {})) for r in data.get("actions", [])},
        }
        errors += [f"{action.id}: {p}" for p in problems(action, documented_ids, local)]
        if action.id in seen:
            errors.append(f"{action.id}: duplicate id")
        seen.add(action.id)
    return errors
