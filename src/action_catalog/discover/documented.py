"""Track A: import documented actions from an OpenAPI 3.0 spec. Deterministic, no LLM.

Generic over any OpenAPI 3.0 spec. Product-specific hints come from the ProductAdapter.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

from action_catalog.adapters import ProductAdapter
from action_catalog.core.models import Action, Auth, RequestTemplate, Source, Verification

METHODS = ("get", "post", "put", "patch", "delete")
IDEMPOTENT_METHODS = {"GET", "PUT", "DELETE"}

# Tokens (from operationId, path segments and summary words) that mark a non-GET
# operation as destructive: it sends a message or moves money. DELETE is always destructive,
# and so is a POST/PUT whose operationId or path says it deletes, removes or revokes.
REMOVE_KEYWORDS = frozenset({"delete", "remove", "revoke"})
SEND_KEYWORDS = frozenset({"send", "resend"})
MONEY_KEYWORDS = frozenset({"payment", "payments", "charge", "refund"})
DESTRUCTIVE_KEYWORDS = SEND_KEYWORDS | MONEY_KEYWORDS

# Text in summary/description that suggests a paid plan is required (heuristic).
# A bare "enterprise" is too loose (e.g. "Enterprise features availability status").
PLAN_GATED_PATTERN = re.compile(
    r"\brequires?\s+(?:an?\s+|the\s+)?enterprise\b"
    r"|\benterprise\s+(?:plans?|access\s+only)\b"
    r"|\bfor\s+enterprise\s+[\w-]+\s+only\b"
    r"|\ban\s+enterprise\s+feature\b"
    r"|\b(?:paid|premium|pro|business|higher)\s+plan\b"
    r"|\bplan\s+upgrade\b|\bupgrade\s+(?:your\s+)?plan\b",
    re.IGNORECASE,
)

MAX_REF_DEPTH = 6
JSON_CONTENT = "application/json"


# ---------------------------------------------------------------- naming


def snake_case(text: str) -> str:
    """camelCase, PascalCase, spaces or dashes -> snake_case."""
    text = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", text)
    text = re.sub(r"[^A-Za-z0-9]+", "_", text)
    return text.strip("_").lower()


def singular(word: str) -> str:
    """Naive English singular, good enough for path segments."""
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word


def derive_operation_id(method: str, path: str) -> str:
    """Readable id from method + path, e.g. GET /contacts/{id} -> get_contact_by_id."""
    segments = [s for s in path.strip("/").split("/") if s]
    words: list[str] = []
    params: list[str] = []
    for i, seg in enumerate(segments):
        if seg.startswith("{"):
            params.append(snake_case(seg.strip("{}")))
            continue
        word = snake_case(seg)
        next_is_param = i + 1 < len(segments) and segments[i + 1].startswith("{")
        words.append(singular(word) if next_is_param else word)
    last_is_literal = bool(segments) and not segments[-1].startswith("{")
    plural_tail = last_is_literal and bool(words) and singular(words[-1]) != words[-1]
    verb = _verb(method, plural_tail)
    if method == "post" and plural_tail:
        words[-1] = singular(words[-1])
    parts = [verb, *words]
    if params:
        parts += ["by", "_and_".join(params)]
    return "_".join(p for p in parts if p)


def _verb(method: str, plural_tail: bool) -> str:
    """GET on a plural collection lists; other methods map to CRUD verbs."""
    if method == "get":
        return "list" if plural_tail else "get"
    return {"post": "create", "put": "update", "patch": "update", "delete": "delete"}[method]


def humanize(text: str) -> str:
    """snake_case id -> 'Sentence case words'."""
    return text.replace("_", " ").strip().capitalize()


def clean_line(text: str | None) -> str:
    return " ".join((text or "").split())


def clean_text(text: str | None) -> str:
    """Collapse inner spaces per line (keeping indentation) and runs of blank lines."""
    lines = [_squeeze(line) for line in (text or "").strip().splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _squeeze(line: str) -> str:
    indent = line[: len(line) - len(line.lstrip())]
    return indent + " ".join(line.split())


def unique_id(base: str, taken: set[str]) -> str:
    """Return base, or base_2, base_3... if already taken. Records the result."""
    candidate, n = base, 2
    while candidate in taken:
        candidate, n = f"{base}_{n}", n + 1
    taken.add(candidate)
    return candidate


# ---------------------------------------------------------------- $ref resolution


class RefResolver:
    """Inline local `$ref`s, with a cycle and depth guard."""

    def __init__(self, spec: dict[str, Any]):
        self.spec = spec

    def lookup(self, ref: str) -> Any:
        if not ref.startswith("#/"):
            raise ValueError(f"Only local $refs are supported: {ref}")
        node: Any = self.spec
        for part in ref[2:].split("/"):
            node = node[part.replace("~1", "/").replace("~0", "~")]
        return node

    def resolve(self, node: Any, stack: tuple[str, ...] = ()) -> Any:
        if isinstance(node, list):
            return [self.resolve(item, stack) for item in node]
        if not isinstance(node, dict):
            return _jsonable(node)
        if "$ref" in node:
            return self._resolve_ref(node, stack)
        return {str(k): self.resolve(v, stack) for k, v in node.items()}

    def _resolve_ref(self, node: dict[str, Any], stack: tuple[str, ...]) -> Any:
        ref = node["$ref"]
        if ref in stack or len(stack) >= MAX_REF_DEPTH:
            reason = "recursive" if ref in stack else f"nested deeper than {MAX_REF_DEPTH}"
            return {"type": "object", "description": f"Truncated: {ref} is {reason}."}
        target = self.resolve(self.lookup(ref), (*stack, ref))
        siblings = {k: v for k, v in node.items() if k != "$ref"}
        if siblings and isinstance(target, dict):
            target = {**target, **self.resolve(siblings, stack)}
        return target


def _jsonable(value: Any) -> Any:
    """YAML can produce dates; the catalog is JSON."""
    if isinstance(value, datetime | date):
        return value.isoformat()
    return value


# ---------------------------------------------------------------- per-operation parts


def collect_parameters(
    path_item: dict[str, Any], op: dict[str, Any], resolver: RefResolver
) -> list[dict[str, Any]]:
    """Path-level params overridden by operation-level ones (same name + location)."""
    merged: dict[tuple[str, str], dict[str, Any]] = {}
    for raw in [*path_item.get("parameters", []), *op.get("parameters", [])]:
        param = resolver.resolve(raw)
        merged[(param["name"], param["in"])] = param
    return list(merged.values())


def param_schema(param: dict[str, Any]) -> dict[str, Any]:
    """JSON Schema for one parameter, keeping its description and example."""
    schema = dict(param.get("schema") or {"type": "string"})
    if param.get("description"):
        schema["description"] = clean_text(param["description"])
    if "example" in param:
        schema.setdefault("example", param["example"])
    if param.get("examples"):
        schema.setdefault("examples", [e.get("value") for e in param["examples"].values()])
    return schema


def json_body_schema(op: dict[str, Any], resolver: RefResolver) -> tuple[dict | None, bool]:
    """(JSON body schema or None, required). Non-JSON bodies return None."""
    body = resolver.resolve(op.get("requestBody") or {})
    content = body.get("content") or {}
    if JSON_CONTENT not in content:
        return None, False
    return content[JSON_CONTENT].get("schema") or {"type": "object"}, bool(body.get("required"))


def non_json_body_types(op: dict[str, Any], resolver: RefResolver) -> list[str]:
    content = resolver.resolve(op.get("requestBody") or {}).get("content") or {}
    return [] if JSON_CONTENT in content else sorted(content)


def build_params(
    params: list[dict[str, Any]], body: dict | None, body_required: bool, auth_headers: set[str]
) -> dict[str, Any]:
    properties: dict[str, Any] = {}
    required: list[str] = []
    for param in params:
        if not is_templated(param, auth_headers):
            continue
        properties[param["name"]] = param_schema(param)
        if param.get("required") or param["in"] == "path":
            required.append(param["name"])
    if body is not None:
        properties["body"] = body
        if body_required:
            required.append("body")
    schema: dict[str, Any] = {"type": "object", "properties": properties}
    if required:
        schema["required"] = required
    return schema


def is_templated(param: dict[str, Any], auth_headers: set[str]) -> bool:
    """Path and query params always; header params only when required and not auth."""
    where = param["in"]
    if where in ("path", "query"):
        return True
    if where == "header":
        return bool(param.get("required")) and param["name"].lower() not in auth_headers
    return False


def build_request(
    method: str, base_url: str, path: str, params: list[dict], has_body: bool, auth_headers: set
) -> RequestTemplate:
    url = base_url.rstrip("/") + re.sub(r"\{([^}]+)\}", r"{{\1}}", path)
    templated = [p for p in params if is_templated(p, auth_headers)]
    return RequestTemplate(
        method=method.upper(),
        url=url,
        query={p["name"]: f"{{{{{p['name']}}}}}" for p in templated if p["in"] == "query"},
        headers={p["name"]: f"{{{{{p['name']}}}}}" for p in templated if p["in"] == "header"},
        body="{{body}}" if has_body else None,
    )


def is_destructive(method: str, op_id: str, path: str, summary: str) -> bool:
    if method == "delete":
        return True
    if method == "get":
        return False
    tokens = set(op_id.split("_"))
    tokens |= {t for seg in path.split("/") for t in snake_case(seg).split("_")}
    if tokens & REMOVE_KEYWORDS:
        return True
    tokens |= set(re.findall(r"[a-z]+", summary.lower()))
    return bool(tokens & DESTRUCTIVE_KEYWORDS)


def plan_gate_reason(tag: str, summary: str, description: str, adapter: ProductAdapter) -> str:
    """Empty string when not plan gated, else the heuristic's reason."""
    if tag in adapter.plan_gated_tags:
        return f"tag {tag!r} is plan gated"
    match = PLAN_GATED_PATTERN.search(f"{summary}\n{description}")
    return f"text mentions {match.group(0)!r}" if match else ""


def produces(op: dict[str, Any], resolver: RefResolver) -> dict[str, str]:
    """{'id': '$.id'} when the first 2xx JSON response has a top-level id."""
    responses = {str(code): r for code, r in (op.get("responses") or {}).items()}
    for code in sorted(c for c in responses if c.startswith("2")):
        response = resolver.resolve(responses[code])
        schema = ((response.get("content") or {}).get(JSON_CONTENT) or {}).get("schema") or {}
        if "id" in (schema.get("properties") or {}):
            return {"id": "$.id"}
        return {}
    return {}


# ---------------------------------------------------------------- security


def api_key_schemes(spec: dict[str, Any], adapter: ProductAdapter) -> set[str]:
    """Names of security schemes that the adapter's API key satisfies."""
    schemes = (spec.get("components") or {}).get("securitySchemes") or {}
    return {
        name
        for name, s in schemes.items()
        if s.get("type") == "apiKey"
        and s.get("in") == "header"
        and str(s.get("name", "")).lower() == adapter.api_key_header.lower()
    }


def auth_header_names(spec: dict[str, Any]) -> set[str]:
    """Header names used by any apiKey scheme; never templated as params."""
    schemes = (spec.get("components") or {}).get("securitySchemes") or {}
    return {
        str(s["name"]).lower()
        for s in schemes.values()
        if s.get("type") == "apiKey" and s.get("in") == "header" and s.get("name")
    }


def other_auth_required(
    op: dict[str, Any], spec: dict[str, Any], key_schemes: set[str]
) -> list[str]:
    """Schemes needed when no security alternative is met by the API key alone."""
    security = op.get("security", spec.get("security")) or []
    if not security or any(set(req) <= key_schemes for req in security):
        return []
    return sorted({name for req in security for name in req if name not in key_schemes})


# ---------------------------------------------------------------- import


def load_spec(spec_path: Path) -> dict[str, Any]:
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with spec_path.open() as f:
        return yaml.load(f, Loader=loader)


def import_openapi(spec_path: Path, adapter: ProductAdapter) -> list[Action]:
    """One documented Action per operation in the spec."""
    spec = load_spec(spec_path)
    ctx = _Context(spec, adapter)
    actions = []
    for path, path_item in (spec.get("paths") or {}).items():
        for method in METHODS:
            if method in path_item:
                actions.append(ctx.action(method, path, path_item, path_item[method]))
    return actions


class _Context:
    """Spec-wide state shared by every operation: resolver, auth, taken ids."""

    def __init__(self, spec: dict[str, Any], adapter: ProductAdapter):
        self.spec = spec
        self.adapter = adapter
        self.resolver = RefResolver(spec)
        self.base_url = ((spec.get("servers") or [{}])[0].get("url")) or adapter.api_base
        self.key_schemes = api_key_schemes(spec, adapter)
        self.auth_headers = auth_header_names(spec) | {adapter.api_key_header.lower()}
        self.taken: set[str] = set()

    def action(self, method: str, path: str, path_item: dict, op: dict) -> Action:
        raw_op_id = op.get("operationId") or derive_operation_id(method, path)
        op_id = snake_case(raw_op_id)
        tag = (op.get("tags") or ["default"])[0]
        domain = snake_case(tag) or "default"
        summary, description = clean_line(op.get("summary")), clean_text(op.get("description"))
        params = collect_parameters(path_item, op, self.resolver)
        body, body_required = json_body_schema(op, self.resolver)
        other_auth = other_auth_required(op, self.spec, self.key_schemes)
        gate = plan_gate_reason(tag, summary, description, self.adapter)
        notes = self._notes(gate, other_auth, non_json_body_types(op, self.resolver))
        action_id = unique_id(f"{domain}.{op_id}", self.taken)
        return Action(
            id=action_id,
            name=summary or humanize(op_id),
            description=description or summary or humanize(op_id),
            domain=domain,
            auth=Auth.api_key,
            request=build_request(
                method, self.base_url, path, params, body is not None, self.auth_headers
            ),
            params=build_params(params, body, body_required, self.auth_headers),
            produces=produces(op, self.resolver),
            destructive=is_destructive(method, op_id, path, summary),
            idempotent=method.upper() in IDEMPOTENT_METHODS,
            plan_gated=bool(gate),
            side_effects=[f"requires {s.replace('-', ' ').replace('_', ' ')}" for s in other_auth],
            verification=Verification(status="documented", note=notes),
            source=Source(kind="openapi", ref=f"{raw_op_id} {method.upper()} {path}"),
        )

    @staticmethod
    def _notes(gate: str, other_auth: list[str], other_bodies: list[str]) -> str | None:
        notes = []
        if gate:
            notes.append(f"plan_gated heuristic: {gate}")
        if other_auth:
            notes.append(f"API key alone is not enough; also requires: {', '.join(other_auth)}")
        if other_bodies:
            notes.append(f"request body is {', '.join(other_bodies)}; not templated")
        return "; ".join(notes) or None
