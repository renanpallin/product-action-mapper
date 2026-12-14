"""Run one catalog action: render its request template, add auth, send it.

Auth is added here, from the action's `auth` field, so templates never hold secrets:
  - api_key: the adapter's API key header, from the credential provider;
  - session: the broker's saved cookies plus the signing-in browser's user agent.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

from action_catalog.adapters import ProductAdapter
from action_catalog.auth import session as S
from action_catalog.core.credentials import require
from action_catalog.core.http import make_client
from action_catalog.core.models import Action, Auth

PLACEHOLDER = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")
_MISSING = object()


class ParamError(ValueError):
    pass


def _lookup(params: dict[str, Any], name: str) -> Any:
    return params.get(name, _MISSING)


def render(template: Any, params: dict[str, Any]) -> Any:
    """Fill {{placeholders}}. A whole-string placeholder keeps the value's type.

    Unset placeholders become _MISSING, so callers can drop optional fields.
    """
    if isinstance(template, dict):
        rendered = {k: render(v, params) for k, v in template.items()}
        return {k: v for k, v in rendered.items() if v is not _MISSING}
    if isinstance(template, list):
        return [x for x in (render(v, params) for v in template) if x is not _MISSING]
    if not isinstance(template, str):
        return template
    whole = PLACEHOLDER.fullmatch(template)
    if whole:
        return _lookup(params, whole[1])

    def sub(m: re.Match) -> str:
        value = _lookup(params, m[1])
        if value is _MISSING:
            raise ParamError(f"missing param {m[1]!r}")
        return value if isinstance(value, str) else json.dumps(value)

    return PLACEHOLDER.sub(sub, template)


def _render_url(url: str, params: dict[str, Any]) -> str:
    def sub(m: re.Match) -> str:
        value = _lookup(params, m[1])
        if value is _MISSING:
            raise ParamError(f"missing path param {m[1]!r}")
        return quote(str(value), safe="")

    return PLACEHOLDER.sub(sub, url)


def check_required(action: Action, params: dict[str, Any]) -> None:
    missing = [r for r in action.params.get("required", []) if r not in params]
    if missing:
        raise ParamError(f"{action.id}: missing required params {missing}")


@dataclass
class Result:
    action_id: str
    ok: bool
    status: int
    body: Any
    request: dict

    def to_dict(self) -> dict:
        return {
            "action_id": self.action_id,
            "ok": self.ok,
            "status": self.status,
            "body": self.body,
            "request": self.request,
        }


def with_defaults(action: Action, params: dict[str, Any]) -> dict[str, Any]:
    """Fill params the caller left out from the schema's `default` values."""
    props = action.params.get("properties", {})
    defaults = {k: v["default"] for k, v in props.items() if isinstance(v, dict) and "default" in v}
    return {**defaults, **params}


def build_request(action: Action, params: dict[str, Any]) -> dict:
    params = with_defaults(action, params)
    check_required(action, params)
    req = action.request
    query = render(req.query, params)
    body = render(req.body, params) if req.body is not None else None
    return {
        "method": req.method,
        "url": _render_url(req.url, params),
        "params": {k: v if isinstance(v, str) else json.dumps(v) for k, v in query.items()},
        "headers": render(req.headers, params),
        "json": None if body is _MISSING else body,
    }


def _auth(adapter: ProductAdapter, action: Action) -> dict:
    if action.auth == Auth.api_key:
        return {"headers": {adapter.api_key_header: require(adapter.api_key_var)}}
    if not S.state_path(adapter).exists():
        raise RuntimeError("No session. Run `catalog login`.")
    return {"headers": S._app_headers(adapter), "cookies": S.session_cookies(adapter)}


def execute(adapter: ProductAdapter, action: Action, params: dict[str, Any]) -> Result:
    request = build_request(action, params)
    auth = _auth(adapter, action)
    headers = {"accept": "application/json", **auth["headers"], **request["headers"]}
    body = {"json": request["json"]}
    ctype = next((v for k, v in headers.items() if k.lower() == "content-type"), "")
    fields = request["json"] if isinstance(request["json"], dict) else None
    as_text = {k: v if isinstance(v, str) else json.dumps(v) for k, v in (fields or {}).items()}
    if fields is not None and "x-www-form-urlencoded" in ctype:
        # some legacy endpoints take form bodies; nested values are sent as JSON strings
        body = {"data": as_text}
    elif fields is not None and "multipart/form-data" in ctype:
        # httpx writes the multipart boundary itself, so drop the template's content-type
        headers = {k: v for k, v in headers.items() if k.lower() != "content-type"}
        body = {"files": {k: (None, v) for k, v in as_text.items()}}
    with make_client(cookies=auth.get("cookies"), headers=headers, follow_redirects=False) as c:
        r = c.request(request["method"], request["url"], params=request["params"], **body)
    try:
        body = r.json()
    except ValueError:
        body = r.text[:2000] or None
    shown = {k: request[k] for k in ("method", "url", "params", "json")}
    return Result(action.id, r.is_success, r.status_code, body, shown)
