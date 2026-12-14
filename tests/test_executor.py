import pytest

from action_catalog.core.models import Action
from action_catalog.runtime.executor import ParamError, build_request, render


def make_action(**request) -> Action:
    return Action.model_validate(
        {
            "id": "x.y",
            "name": "y",
            "description": "",
            "domain": "x",
            "auth": "api_key",
            "request": {"method": "POST", "url": "https://h/lists/{{listId}}/c", **request},
            "params": {"type": "object", "required": ["listId"]},
            "destructive": False,
            "idempotent": False,
            "verification": {"status": "documented"},
            "source": {"kind": "openapi", "ref": "r"},
        }
    )


def test_whole_placeholder_keeps_type_and_partial_is_stringified():
    assert render("{{body}}", {"body": {"a": [1]}}) == {"a": [1]}
    assert render("id-{{n}}", {"n": 5}) == "id-5"


def test_unset_optional_query_and_body_fields_are_dropped():
    a = make_action(
        query={"limit": "{{limit}}", "sort": "{{sort}}"},
        body={"name": "{{name}}", "folderId": "{{folderId}}"},
    )
    req = build_request(a, {"listId": "a b", "limit": 10, "name": "L"})
    assert req["url"] == "https://h/lists/a%20b/c"
    assert req["params"] == {"limit": "10"}
    assert req["json"] == {"name": "L"}


def test_missing_required_param_fails_before_sending():
    with pytest.raises(ParamError, match="listId"):
        build_request(make_action(), {})


def test_bracket_param_names_work():
    a = make_action(query={"price[lte]": "{{price[lte]}}"})
    assert build_request(a, {"listId": 1, "price[lte]": 9})["params"] == {"price[lte]": "9"}


def test_schema_defaults_fill_missing_params():
    a = make_action(query={"page": "{{page}}"})
    a.params["properties"] = {"page": {"type": "integer", "default": 1}}
    assert build_request(a, {"listId": 1})["params"] == {"page": "1"}
    assert build_request(a, {"listId": 1, "page": 3})["params"] == {"page": "3"}
