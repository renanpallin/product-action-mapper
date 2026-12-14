from action_catalog.verify.replay import jsonpath, substitute


def test_jsonpath_and_substitution():
    assert jsonpath({"a": {"b": [{"c": 3}]}}, "$.a.b[0].c") == 3
    assert jsonpath({"a": 1}, "$.x.y") is None
    env = {"listId": 7, "run": "abc"}
    assert substitute({"ids": ["${listId}"], "name": "zz-${run}"}, env) == {
        "ids": [7],
        "name": "zz-abc",
    }


def test_failure_classification():
    from action_catalog.verify.replay import classify_failure

    gate = {"message": "plan not eligible for using whatsapp"}
    assert classify_failure(403, gate) == "plan_gated"
    assert classify_failure(400, {"message": "Upgrade to Enterprise plan"}) == "plan_gated"
    assert classify_failure(400, {"code": "missing_parameter"}) == "client_error"
