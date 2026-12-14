import json
import re
from pathlib import Path

import pytest

from action_catalog.adapters import ProductAdapter, get_adapter
from action_catalog.build.catalog import build_catalog
from action_catalog.core.models import Action, Catalog
from action_catalog.discover.documented import derive_operation_id, import_openapi, unique_id

ADAPTER = ProductAdapter(
    name="example",
    api_base="https://fallback.example.com",
    api_key_header="api-key",
    api_key_var="EXAMPLE_API_KEY",
    spec_url="",
    smoke_path="/account",
    app_url="",
    app_host="",
    email_var="",
    password_var="",
    plan_gated_tags=("Admin",),
)

SPEC = """
openapi: 3.0.1
servers:
  - url: https://api.example.com/v1
security:
  - api-key: []
  - partner-key: []
components:
  securitySchemes:
    api-key: {type: apiKey, in: header, name: api-key}
    partner-key: {type: apiKey, in: header, name: partner-key}
  schemas:
    Address:
      type: object
      properties:
        city: {type: string, example: Paris}
    Contact:
      type: object
      properties:
        id: {type: integer}
        email: {type: string, format: email}
        address: {$ref: '#/components/schemas/Address'}
    Node:
      type: object
      properties:
        name: {type: string}
        child: {$ref: '#/components/schemas/Node'}
paths:
  /contacts/{contactId}:
    parameters:
      - {name: contactId, in: path, required: true, schema: {type: integer},
         description: "  The   contact id  "}
    get:
      operationId: getContactInfo
      tags: [Contacts]
      summary: "  Get   a contact "
      parameters:
        - name: fields
          in: query
          schema: {type: string, enum: [email, name]}
          description: Fields to return
      responses:
        '200':
          content:
            application/json:
              schema: {$ref: '#/components/schemas/Contact'}
    delete:
      operationId: deleteContact
      tags: [contacts]
      summary: Delete a contact
      responses:
        '204': {description: deleted}
  /contacts/{contactId}/lists:
    get:
      tags: [Contacts]
      parameters:
        - {name: contactId, in: path, required: true, schema: {type: integer}}
        - {name: limit, in: query, required: true, example: 10,
           schema: {type: integer, format: int64}}
      responses:
        '200': {description: ok}
  /contacts:
    post:
      operationId: createContact
      tags: [Contacts]
      description: Creates a contact. Requires Enterprise plan.
      requestBody:
        required: true
        content:
          application/json:
            schema: {$ref: '#/components/schemas/Contact'}
      responses:
        '201':
          content:
            application/json:
              schema:
                type: object
                properties:
                  id: {type: integer}
  /trees:
    post:
      operationId: createTree
      tags: [Trees]
      summary: Create a tree
      requestBody:
        content:
          application/json:
            schema: {$ref: '#/components/schemas/Node'}
      responses:
        '200': {description: ok}
  /emails/send:
    post:
      operationId: sendEmail
      tags: [Transactional Emails]
      summary: Send an email
      parameters:
        - {name: X-Request-Id, in: header, required: true, schema: {type: string}}
        - {name: api-key, in: header, required: true, schema: {type: string}}
      requestBody:
        content:
          application/json:
            schema: {type: object, properties: {to: {type: string}}}
      responses:
        '201': {description: sent}
  /partners/report:
    get:
      operationId: getPartnerReport
      tags: [Admin]
      summary: Partner report
      security:
        - partner-key: []
      responses:
        '200': {description: ok}
"""


@pytest.fixture(scope="module")
def actions(tmp_path_factory) -> dict[str, Action]:
    path = tmp_path_factory.mktemp("spec") / "openapi.yml"
    path.write_text(SPEC)
    return {a.id: a for a in import_openapi(path, ADAPTER)}


def test_ids_and_domains(actions):
    assert sorted(actions) == [
        "admin.get_partner_report",
        "contacts.create_contact",
        "contacts.delete_contact",
        "contacts.get_contact_info",
        "contacts.list_contact_lists_by_contact_id",
        "transactional_emails.send_email",
        "trees.create_tree",
    ]


def test_path_and_query_params(actions):
    a = actions["contacts.get_contact_info"]
    assert a.name == "Get a contact"
    assert a.description == "Get a contact"
    assert a.request.method == "GET"
    assert a.request.url == "https://api.example.com/v1/contacts/{{contactId}}"
    assert a.request.query == {"fields": "{{fields}}"}
    assert a.request.headers == {}
    assert a.request.body is None
    props = a.params["properties"]
    assert props["contactId"] == {"type": "integer", "description": "The contact id"}
    assert props["fields"]["enum"] == ["email", "name"]
    assert a.params["required"] == ["contactId"]
    assert a.produces == {"id": "$.id"}
    assert (a.destructive, a.idempotent, a.plan_gated) == (False, True, False)
    assert a.source.ref == "getContactInfo GET /contacts/{contactId}"
    assert a.verification.status == "documented"


def test_missing_operation_id(actions):
    a = actions["contacts.list_contact_lists_by_contact_id"]
    assert a.name == "List contact lists by contact id"
    assert a.source.ref.startswith("list_contact_lists_by_contact_id GET ")
    assert a.params["properties"]["limit"]["example"] == 10
    assert a.params["properties"]["limit"]["format"] == "int64"
    assert a.params["required"] == ["contactId", "limit"]


def test_body_with_nested_ref(actions):
    a = actions["contacts.create_contact"]
    assert a.request.body == "{{body}}"
    body = a.params["properties"]["body"]
    assert body["properties"]["address"]["properties"]["city"]["example"] == "Paris"
    assert a.params["required"] == ["body"]
    assert a.idempotent is False
    assert a.plan_gated is True
    assert "heuristic: " in a.verification.note


def test_recursive_ref_is_truncated(actions):
    body = actions["trees.create_tree"].params["properties"]["body"]
    child = body["properties"]["child"]
    assert child["type"] == "object"
    assert "Truncated" in child["description"]
    assert "required" not in actions["trees.create_tree"].params


def test_delete_is_destructive(actions):
    a = actions["contacts.delete_contact"]
    assert a.domain == "contacts"  # merged with "Contacts"
    assert (a.destructive, a.idempotent) == (True, True)


def test_send_is_destructive_and_templates_non_auth_header(actions):
    a = actions["transactional_emails.send_email"]
    assert a.destructive is True
    assert a.request.headers == {"X-Request-Id": "{{X-Request-Id}}"}
    assert "api-key" not in a.params["properties"]


def test_partner_key_only(actions):
    a = actions["admin.get_partner_report"]
    assert a.side_effects == ["requires partner key"]
    assert "partner-key" in a.verification.note
    assert a.plan_gated is True  # tag listed in adapter.plan_gated_tags
    assert actions["contacts.get_contact_info"].side_effects == []


def test_derive_operation_id():
    assert derive_operation_id("get", "/contacts/{identifier}") == "get_contact_by_identifier"
    assert derive_operation_id("get", "/crm/deals") == "list_crm_deals"
    assert derive_operation_id("post", "/crm/deals") == "create_crm_deal"
    assert derive_operation_id("get", "/corporate/masterAccount") == "get_corporate_master_account"


def test_unique_id_suffixes_only_on_collision():
    taken: set[str] = set()
    assert [unique_id("a.b", taken) for _ in range(3)] == ["a.b", "a.b_2", "a.b_3"]


def test_build_catalog_writes_files(tmp_path):
    spec = tmp_path / "products" / "example" / "discovery" / "openapi.yml"
    spec.parent.mkdir(parents=True)
    spec.write_text(SPEC)
    catalog = build_catalog(ADAPTER, root=tmp_path)
    assert catalog.discovered == []
    ids = [a.id for a in catalog.documented]
    assert ids == sorted(ids)
    out = tmp_path / "products" / "example" / "catalog"
    written = Catalog.model_validate_json((out / "catalog.json").read_text())
    assert len(written.documented) == 7
    assert json.loads((out / "schema.json").read_text())["title"] == "Catalog"


REAL_SPEC = Path(__file__).parent.parent / "products" / "brevo" / "discovery" / "openapi.yml"
PLACEHOLDER = re.compile(r"\{\{([^}]+)\}\}")


@pytest.mark.skipif(not REAL_SPEC.exists(), reason="run `catalog fetch-spec` first")
def test_real_brevo_spec():
    actions = import_openapi(REAL_SPEC, get_adapter("brevo"))
    assert len(actions) == 321
    assert len({a.id for a in actions}) == 321
    for action in actions:
        Action.model_validate(action.model_dump())
        templated = json.dumps([action.request.url, action.request.query, action.request.body])
        missing = set(PLACEHOLDER.findall(templated)) - set(action.params["properties"])
        assert not missing, f"{action.id}: {missing}"


def test_post_that_removes_or_revokes_is_destructive():
    from action_catalog.discover.documented import is_destructive

    assert is_destructive(
        "post", "remove_contact_from_list", "/contacts/lists/{id}/contacts/remove", ""
    )
    assert is_destructive("post", "batch_delete_object_records", "/objects/{t}/batch/delete", "")
    assert is_destructive("put", "put_revoke_user_permission", "/organization/user/revoke", "")
    assert not is_destructive("post", "create_list", "/contacts/lists", "Create a list")
