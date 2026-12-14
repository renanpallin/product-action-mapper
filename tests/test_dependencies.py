from action_catalog.build.dependencies import infer_dependencies
from action_catalog.core.models import Action


def act(id_, method, url, produces=None, domain="contacts"):
    return Action.model_validate(
        {
            "id": id_,
            "name": id_,
            "description": "",
            "domain": domain,
            "auth": "api_key",
            "request": {"method": method, "url": url},
            "params": {"type": "object"},
            "produces": produces or {},
            "destructive": False,
            "idempotent": False,
            "verification": {"status": "documented"},
            "source": {"kind": "openapi", "ref": "r"},
        }
    )


def test_links_id_params_to_create_actions_and_ignores_short_nouns():
    create_list = act("contacts.create_list", "POST", "https://h/contacts/lists", {"id": "$.id"})
    create_group = act("x.create_group", "POST", "https://h/groups", {"id": "$.id"}, "x")
    add = act("contacts.add", "POST", "https://h/contacts/lists/{{listId}}/contacts/add")
    loyalty = act("x.balance", "GET", "https://h/programs/{{pid}}")
    infer_dependencies([create_list, create_group, add, loyalty])
    assert add.consumes == {"listId": "contacts.create_list.id"}
    assert loyalty.consumes == {}
