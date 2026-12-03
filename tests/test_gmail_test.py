from unittest.mock import patch

import pytest
from django.test import override_settings
from django.urls import reverse

from outreach.gmail_test import SESSION_KEY, _cipher
from tests.test_outreach_drafts import approved_workspace

pytestmark = pytest.mark.django_db


@pytest.fixture
def gmail_workspace(client, settings):
    user, org, *_ = approved_workspace()
    client.force_login(user)
    settings.GMAIL_TEST_ENABLED = True
    settings.GMAIL_TEST_CLIENT_ID = "test-client"
    settings.GMAIL_TEST_CLIENT_SECRET = "test-secret"
    settings.GMAIL_TEST_REDIRECT_URI = (
        "http://127.0.0.1:8000/integrations/gmail/callback/"
    )
    return user, org, reverse("outreach:gmail-test", args=[org.slug])


def connect_session(client, user, org):
    session = client.session
    session[SESSION_KEY] = {
        "organization": org.pk,
        "user": user.pk,
        "email": "self@example.test",
        "expires": 9999999999,
        "token": _cipher().encrypt(b"private-access-token").decode(),
        "send_nonce": "once",
    }
    session.save()


def test_disabled_and_production_are_unavailable(client, gmail_workspace):
    _, _, url = gmail_workspace
    with override_settings(GMAIL_TEST_ENABLED=False):
        assert client.get(url).status_code == 404
    with override_settings(IS_PRODUCTION=True):
        assert client.get(url).status_code == 404


def test_connect_binds_state_and_does_not_send(client, gmail_workspace):
    user, org, url = gmail_workspace
    with patch("outreach.gmail_test._flow") as flow:
        flow.return_value.authorization_url.return_value = (
            "https://accounts.google.com/test",
            "state",
        )
        response = client.post(url, {"action": "connect"})
    assert response.status_code == 302
    pending = client.session["gmail_test_pending"]
    assert pending["organization"] == org.pk
    assert pending["user"] == user.pk
    assert pending["state"] == "state"
    assert "send_self_test" not in str(flow.mock_calls)


def test_callback_rejects_wrong_state_and_replay(client, gmail_workspace):
    _, _, url = gmail_workspace
    with patch("outreach.gmail_test._flow") as flow:
        flow.return_value.authorization_url.return_value = (
            "https://accounts.google.com/test",
            "right",
        )
        client.post(url, {"action": "connect"})
    callback = reverse("outreach:gmail-test-callback")
    with patch("outreach.gmail_test._flow") as flow:
        assert (
            client.get(callback, {"state": "wrong", "code": "secret"}).status_code
            == 400
        )
        assert (
            client.get(callback, {"state": "right", "code": "secret"}).status_code
            == 400
        )
        flow.assert_not_called()


def test_send_is_self_only_once_and_token_not_rendered(client, gmail_workspace):
    user, org, url = gmail_workspace
    connect_session(client, user, org)
    page = client.get(url)
    assert b"private-access-token" not in page.content
    with patch("outreach.gmail_test.send_self_test") as send:
        response = client.post(
            url, {"action": "send", "nonce": "once", "to": "other@example.test"}
        )
        assert response.status_code == 302
        client.post(url, {"action": "send", "nonce": "once"})
        send.assert_called_once_with("private-access-token", "self@example.test")


def test_failed_send_is_not_retried(client, gmail_workspace):
    user, org, url = gmail_workspace
    connect_session(client, user, org)
    with patch(
        "outreach.gmail_test.send_self_test", side_effect=RuntimeError("private token")
    ) as send:
        client.post(url, {"action": "send", "nonce": "once"})
        response = client.get(url)
        assert b"private token" not in response.content
        assert b"could not be confirmed" in response.content
        client.post(url, {"action": "send", "nonce": "once"})
        assert send.call_count == 1


def test_disconnect_removes_connection(client, gmail_workspace):
    user, org, url = gmail_workspace
    connect_session(client, user, org)
    client.post(url, {"action": "disconnect"})
    assert SESSION_KEY not in client.session


def test_callback_encrypts_token_and_uses_verified_identity(client, gmail_workspace):
    user, org, url = gmail_workspace
    with patch("outreach.gmail_test._flow") as factory:
        flow = factory.return_value
        flow.authorization_url.return_value = (
            "https://accounts.google.com/test",
            "state",
        )
        flow.credentials.token = "secret-access"
        flow.oauth2session.token = {"expires_at": 9999999999}
        client.post(url, {"action": "connect"})
        with patch("outreach.gmail_test.AuthorizedSession") as transport:
            session = transport.return_value.__enter__.return_value
            session.get.return_value.json.return_value = {
                "email": "self@example.test",
                "email_verified": True,
            }
            response = client.get(
                reverse("outreach:gmail-test-callback"),
                {"state": "state", "code": "code"},
            )
        assert response.url == url
        connection = client.session[SESSION_KEY]
        assert connection["organization"] == org.pk
        assert connection["user"] == user.pk
        assert connection["token"] != "secret-access"
        assert _cipher().decrypt(connection["token"].encode()) == b"secret-access"
        assert "gmail_test_pending" not in client.session


def test_provider_request_contains_only_fixed_self_message():
    from outreach.gmail_test import send_self_test

    with patch("outreach.gmail_test.AuthorizedSession") as transport:
        session = transport.return_value.__enter__.return_value
        session.post.return_value.json.return_value = {"id": "provider-id"}
        send_self_test("token", "self@example.test")
        assert session.post.call_count == 1
        call = session.post.call_args
        assert call.kwargs["timeout"] == 20
        import base64

        raw = base64.urlsafe_b64decode(call.kwargs["json"]["raw"])
        assert b"To: self@example.test" in raw
        assert b"No candidate information" in raw


def test_expired_and_wrong_workspace_connections_cannot_send(client, gmail_workspace):
    user, org, url = gmail_workspace
    connect_session(client, user, org)
    for change in ({"expires": 0}, {"organization": org.pk + 1000}):
        session = client.session
        session[SESSION_KEY].update(change)
        session.save()
        with patch("outreach.gmail_test.send_self_test") as send:
            client.post(url, {"action": "send", "nonce": "once"})
            send.assert_not_called()


def test_revoked_membership_blocks_connection(client, gmail_workspace):
    from accounts.models import OrganizationMembership

    user, org, url = gmail_workspace
    OrganizationMembership.objects.filter(user=user, organization=org).update(
        is_active=False
    )
    assert client.get(url).status_code == 404


def test_signed_cookie_sessions_cannot_connect(client, gmail_workspace, settings):
    _, _, url = gmail_workspace
    settings.SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
    from outreach.gmail_test import _configured

    assert not _configured()


def test_safe_diagnostics_never_include_exception_or_provider_text():
    from oauthlib.oauth2 import InvalidClientError
    from requests import HTTPError, Response

    from outreach.gmail_test import _connection_error

    secret = "private-credential-do-not-display"
    error = InvalidClientError(description=secret)
    result = _connection_error(error, "token_exchange")
    assert "invalid_client" in result and secret not in result
    warning = Warning(secret)
    warning.new_scope = [secret]
    assert "token_scope_changed" in _connection_error(warning, "token_exchange")
    assert secret not in _connection_error(warning, "token_exchange")
    response = Response()
    response.status_code = 403
    response._content = secret.encode()
    result = _connection_error(HTTPError(secret, response=response), "google_identity")
    assert "google_identity_403" in result and secret not in result
    assert "session_storage_unexpected" in _connection_error(
        RuntimeError(secret), "session_storage"
    )
