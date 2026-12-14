from unittest.mock import MagicMock

import pytest

from action_catalog.adapters import get_adapter

BREVO = get_adapter("brevo")


def page_at(url: str, password_fields: int = 0) -> MagicMock:
    page = MagicMock()
    page.url = url
    page.locator.return_value.count.return_value = password_fields
    return page


@pytest.mark.parametrize(
    "url",
    [
        "https://login.brevo.com/",
        "https://app.brevo.com/2fa/login/new-device/abc123",
        "https://app.brevo.com/login",
    ],
)
def test_sign_in_screens_are_not_signed_in(url):
    assert not BREVO.is_signed_in(page_at(url))


def test_password_field_means_not_signed_in():
    assert not BREVO.is_signed_in(page_at("https://app.brevo.com/", password_fields=1))


def test_app_page_is_signed_in():
    assert BREVO.is_signed_in(page_at("https://app.brevo.com/contact/list"))


@pytest.mark.parametrize(
    ("method", "url", "blocked"),
    [
        ("GET", "https://x.brevo.com/campaigns/1/send", False),
        ("DELETE", "https://x.brevo.com/lists/3", True),
        ("POST", "https://x.brevo.com/campaigns/1/sendNow", True),
        ("POST", "https://x.brevo.com/campaigns/1/schedule", True),
        ("POST", "https://x.brevo.com/account/logout", True),
        ("POST", "https://x.brevo.com/contacts/lists", False),
    ],
)
def test_danger_guard(method, url, blocked):
    from action_catalog.discover.capture import is_dangerous

    assert bool(is_dangerous(BREVO, method, url, None)) is blocked


def test_ordinary_field_values_do_not_trip_the_guard():
    from action_catalog.discover.capture import is_dangerous

    form = '{"name": "zz", "type": "subscription"}'
    assert not is_dangerous(BREVO, "POST", "https://forms-api.brevo.com/forms", form)
    assert is_dangerous(BREVO, "POST", "https://x.brevo.com/api", '{"action": "sendNow"}')
