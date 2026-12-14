from action_catalog.discover.group import template_path


def test_ids_become_named_params():
    assert template_path("/v2/lists/123/contacts") == ("/v2/lists/{{listId}}/contacts", ["listId"])
    tpl, params = template_path("/campaigns/0a1b2c3d4e5f60718293a4b5/stats/42")
    assert tpl == "/campaigns/{{campaignId}}/stats/{{statId}}"


def test_plain_words_are_kept():
    assert template_path("/sidebar/api/header/info") == ("/sidebar/api/header/info", [])


def test_flows_only_match_traffic_from_the_same_worker():
    from action_catalog.discover.group import _flow_for

    flows = [(100.0, "contacts", "create list", "1"), (101.0, "campaigns", "create campaign", "2")]
    assert _flow_for(105.0, flows, "1") == "contacts: create list"
    assert _flow_for(105.0, flows, "2") == "campaigns: create campaign"
    assert _flow_for(105.0, flows, None) is None
