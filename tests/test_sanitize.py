import json

from action_catalog.discover.sanitize import Scrubber, sanitize_file


def test_scrubs_secrets_pii_and_identity_everywhere(tmp_path):
    raw = tmp_path / "t.jsonl"
    records = [
        {
            "ts": 1,
            "page": "https://app.x.com/c?token=abc",
            "method": "GET",
            "url": "https://api.x.com/me?session=s1&page=2",
            "status": 200,
            "request_headers": {"cookie": "auth=SECRET", "x-csrf-token": "T", "accept": "*/*"},
            "response_body": json.dumps(
                {
                    "email": "jane@corp.com",
                    "fullName": "Kathryn Janeway",
                    "apiKey": "K",
                    "lists": [{"id": 7, "name": "News"}],
                }
            ),
        },
        {
            "ts": 2,
            "page": "",
            "method": "POST",
            "url": "https://api.x.com/notes",
            "request_body": json.dumps(
                {"text": "hello Janeway at jane@corp.com", "to": "bot@example.com"}
            ),
            "status": 201,
        },
    ]
    raw.write_text("".join(json.dumps(r) + "\n" for r in records))
    out = sanitize_file(raw, tmp_path / "out").read_text()
    for leaked in ("SECRET", "jane@corp.com", "Janeway", '"K"', "abc", "s1"):
        assert leaked not in out
    assert "bot@example.com" in out and '"News"' in out and "page=2" in out
    first = json.loads(out.splitlines()[0])
    assert "cookie" not in first["request_headers"]
    assert first["request_headers"]["x-csrf-token"] == "<redacted>"


def test_form_bodies_are_scrubbed():
    assert Scrubber().body("password=hunter2&name=x") == {"password": "<redacted>", "name": "x"}


def test_only_token_like_cookie_values_count_as_secrets():
    from action_catalog.discover.sanitize import looks_secret

    assert looks_secret("a8f3K29xQm71ZpL0vW4nB6cY")
    assert not looks_secret("https://www.brevo.com/")
    assert not looks_secret("America/Sao_Paulo")
    assert not looks_secret("true")


def test_account_identity_is_scrubbed_everywhere_case_insensitive():
    from action_catalog.discover.sanitize import identity_values

    ident = identity_values({"userInfo": {"fname": "Ada", "lname": "Lovelace"}})
    s = Scrubber(ident)
    out = s.value("", {"name": "ADA LOVELACE", "note": "owner lovelace", "lists": "News"})
    assert "Lovelace".lower() not in json.dumps(out).lower()
    assert out["lists"] == "News"


def test_common_words_in_pii_fields_do_not_corrupt_other_text():
    s = Scrubber()
    s.body(json.dumps({"login": "owner", "sms": "mail", "firstName": "Grace Hopper"}))
    assert s.url("https://x/segment/all-contact-owners") == "https://x/segment/all-contact-owners"
    assert s.text("email-campaign by Grace Hopper") == "email-campaign by <pii>"


def test_only_person_like_values_are_learned():
    from action_catalog.discover.sanitize import looks_like_identity

    assert looks_like_identity("Grace Hopper") and looks_like_identity("gh@corp.com")
    assert not looks_like_identity("Phone") and not looks_like_identity("owner")


def test_scan_flags_the_adapters_secret_pattern(tmp_path):
    from action_catalog.adapters import get_adapter
    from action_catalog.discover.sanitize import scan_for_secrets

    leaked = tmp_path / "leak.txt"
    leaked.write_text("key: xkeysib-" + "a" * 64)
    clean = tmp_path / "clean.txt"
    clean.write_text("key: xkeysib-21881axxxxxxxx (masked example)")
    hits = scan_for_secrets(get_adapter("brevo"), [leaked, clean])
    assert len(hits) == 1 and "leak.txt" in hits[0]


def test_account_identifiers_become_placeholders_everywhere():
    from action_catalog.discover.group import template_path
    from action_catalog.discover.sanitize import Scrubber, identity_values

    record = {"client_id": 13131672, "url": "/sms/client/13131672/status", "name": "List A"}
    scrub = Scrubber(identity_values(record))
    out = scrub.value("", record)
    assert out["client_id"] == "<client_id>"
    assert "13131672" not in out["url"] and out["name"] == "List A"
    assert template_path(out["url"])[0] == "/sms/client/{{clientId}}/status"
