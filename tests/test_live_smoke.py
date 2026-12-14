import pytest

from action_catalog.adapters import get_adapter
from action_catalog.auth import session
from action_catalog.core.credentials import get_provider
from action_catalog.runtime import public_api

pytestmark = pytest.mark.live
BREVO = get_adapter("brevo")


@pytest.mark.skipif(not get_provider().get("BREVO_API_KEY"), reason="no API key")
def test_public_api_key_works():
    assert public_api.smoke(BREVO)["status"] == 200


@pytest.mark.skipif(not session.state_path(BREVO).exists(), reason="run `catalog login` first")
def test_saved_session_is_valid():
    assert session.check_session(BREVO)
