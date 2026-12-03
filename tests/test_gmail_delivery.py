import json
import time
import uuid
from unittest.mock import patch

import pytest
from cryptography.fernet import Fernet
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse
from google.auth.exceptions import RefreshError

from accounts.models import OrganizationMembership
from candidates.models import CandidateSource
from outreach import gmail
from outreach.models import (
    GmailAccount,
    GmailAccountEvent,
    GmailDelivery,
    OutreachDraftApproval,
)
from outreach.workflow import edit_outreach_draft
from tests.test_outreach_workflow import workflow_workspace

pytestmark = pytest.mark.django_db


@pytest.fixture
def setup(settings):
    settings.GMAIL_ENABLED = True
    settings.GMAIL_CLIENT_ID = "client.apps.googleusercontent.com"
    settings.GMAIL_CLIENT_SECRET = "secret-not-rendered"
    settings.GMAIL_TOKEN_ENCRYPTION_KEY = Fernet.generate_key().decode()
    settings.GMAIL_REDIRECT_URI = (
        "http://127.0.0.1:8000/integrations/gmail/account/callback/"
    )
    values = workflow_workspace()
    user, org, candidate = values[:3]
    candidate.email = "controlled@example.test"
    candidate.save()
    OrganizationMembership.objects.filter(user=user, organization=org).update(
        role="admin"
    )
    account = GmailAccount.objects.create(
        organization=org,
        email="sender@example.test",
        generation=uuid.uuid4(),
        connected_by=user,
        encrypted_credentials=gmail.token_cipher()
        .encrypt(b'{"refresh_token":"private-refresh"}')
        .decode(),
    )
    return user, org, candidate, values[-1], account


def send_url(org, draft):
    return reverse("outreach:gmail-send", args=[org.slug, draft.pk])


def test_preview_never_sends_and_explicit_post_records_exact_draft(client, setup):
    user, org, candidate, draft, account = setup
    client.force_login(user)
    with (
        patch("outreach.gmail.provider_send", return_value="gmail-message") as send,
        patch("outreach.gmail.access_token", return_value="access"),
    ):
        response = client.get(send_url(org, draft))
        send.assert_not_called()
        assert not GmailDelivery.objects.exists()
        assert not OutreachDraftApproval.objects.filter(draft=draft).exists()
        assert account.email.encode() in response.content
        assert b"private-refresh" not in response.content
        token = response.context["confirmation"]
        response = client.post(
            send_url(org, draft), {"action": "send", "confirmation": token}
        )
        assert response.status_code == 302
        result = GmailDelivery.objects.get()
        assert result.status == "accepted"
        assert result.draft == draft and result.actor == user
        assert result.sender == account.email and result.recipient == candidate.email
        assert result.provider_message_id == "gmail-message"
        assert OutreachDraftApproval.objects.filter(
            draft=draft, approved_by=user
        ).exists()
        assert send.call_count == 1
        client.post(send_url(org, draft), {"action": "send", "confirmation": token})
        assert send.call_count == 1


def test_unique_decision_claim_blocks_edited_version(setup):
    user, _, _, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", return_value="id"),
    ):
        gmail.send_draft(draft=draft, user=user, confirmation=token)
    edited = edit_outreach_draft(
        draft=draft, user=user, subject="Changed", body="New wording"
    )
    with pytest.raises(ValidationError, match="already exists"):
        gmail.claim_delivery(
            edited, user, gmail.confirmation_token(edited, account, user)
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        GmailDelivery.objects.create(
            decision=draft.review_decision,
            draft=edited,
            sender=account.email,
            recipient="x@example.test",
            account_generation=account.generation,
        )


@pytest.mark.parametrize(
    "change", ["recipient", "sender", "disconnect", "withdraw", "draft", "membership"]
)
def test_changed_inputs_block_before_network(setup, change):
    user, org, candidate, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)
    if change == "recipient":
        candidate.email = "changed@example.test"
        candidate.save()
    elif change == "sender":
        account.generation = uuid.uuid4()
        account.save()
    elif change == "disconnect":
        gmail.disconnect_account(org, user)
    elif change == "withdraw":
        CandidateSource.objects.filter(candidate=candidate).update(
            contact_permission="withdrawn"
        )
    elif change == "draft":
        edit_outreach_draft(
            draft=draft, user=user, subject="New version", body="New body"
        )
    else:
        OrganizationMembership.objects.filter(user=user, organization=org).update(
            is_active=False
        )
    with patch("outreach.gmail.provider_send") as send:
        with pytest.raises((ValidationError, PermissionDenied)):
            gmail.send_draft(draft=draft, user=user, confirmation=token)
        send.assert_not_called()
    assert not GmailDelivery.objects.exists()


def test_invalid_confirmation_and_disabled_configuration_block(setup, settings):
    user, _, _, draft, account = setup
    with pytest.raises(ValidationError, match="expired"):
        gmail.claim_delivery(draft, user, "tampered")
    settings.GMAIL_ENABLED = False
    with pytest.raises(ValidationError, match="connect"):
        gmail.claim_delivery(
            draft, user, gmail.confirmation_token(draft, account, user)
        )


@pytest.mark.parametrize(
    "failure,status",
    [
        (RuntimeError("secret-response"), "unknown"),
        (gmail.GmailUnavailableError("provider_rejected"), "failed"),
    ],
)
def test_ambiguous_and_rejected_sends_never_retry(setup, failure, status):
    user, _, _, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", side_effect=failure) as send,
    ):
        result = gmail.send_draft(draft=draft, user=user, confirmation=token)
        assert result.status == status
        assert "secret-response" not in result.failure_code
        with pytest.raises(ValidationError):
            gmail.send_draft(draft=draft, user=user, confirmation=token)
        assert send.call_count == 1


def test_admin_only_connection_management_and_local_disconnect(client, setup):
    user, org, _, _, account = setup
    client.force_login(user)
    url = reverse("outreach:email-accounts", args=[org.slug])
    OrganizationMembership.objects.filter(user=user, organization=org).update(
        role="recruiter"
    )
    assert client.get(url).status_code == 200
    assert client.post(url, {"action": "disconnect"}).status_code == 403
    OrganizationMembership.objects.filter(user=user, organization=org).update(
        role="admin"
    )
    assert client.post(url, {"action": "disconnect"}).status_code == 302
    account.refresh_from_db()
    assert not account.encrypted_credentials and not account.is_active
    assert GmailAccountEvent.objects.get().action == "disconnected"


def test_other_organization_cannot_view_draft_or_sender(client, setup):
    from tests.test_outreach_drafts import approved_workspace

    _, org, _, draft, _ = setup
    other_user, *_ = approved_workspace(username="other")
    client.force_login(other_user)
    assert client.get(send_url(org, draft)).status_code == 404
    assert (
        client.get(reverse("outreach:email-accounts", args=[org.slug])).status_code
        == 404
    )


def test_persistent_callback_state_replay_and_encrypted_save(client, setup):
    user, org, _, _, account = setup
    client.force_login(user)
    url = reverse("outreach:email-accounts", args=[org.slug])
    callback = reverse("outreach:gmail-callback")
    old_generation = account.generation
    with patch("outreach.gmail.oauth_flow") as flow:
        flow.return_value.authorization_url.return_value = (
            "https://accounts.google.com/test",
            "state",
        )
        assert client.post(url, {"action": "connect"}).status_code == 302
        assert (
            flow.return_value.authorization_url.call_args.kwargs["access_type"]
            == "offline"
        )
    encrypted = gmail.token_cipher().encrypt(b"private-new-token").decode()
    with patch(
        "outreach.gmail.exchange_identity", return_value=(account.email, encrypted)
    ) as exchange:
        assert (
            client.get(callback, {"state": "state", "code": "private-code"}).status_code
            == 302
        )
        assert (
            client.get(callback, {"state": "state", "code": "private-code"}).status_code
            == 400
        )
        assert exchange.call_count == 1
    account.refresh_from_db()
    assert account.generation != old_generation
    assert "private-new-token" not in account.encrypted_credentials
    assert b"private-new-token" not in client.get(url).content


def test_expired_or_wrong_state_never_exchanges_code(client, setup):
    user, org, _, _, _ = setup
    client.force_login(user)
    session = client.session
    session["gmail_account_pending"] = {
        "user": user.pk,
        "state": "right",
        "created": time.time() - 700,
        "slug": org.slug,
    }
    session.save()
    with patch("outreach.gmail.exchange_identity") as exchange:
        assert (
            client.get(
                reverse("outreach:gmail-callback"), {"state": "right", "code": "code"}
            ).status_code
            == 400
        )
        exchange.assert_not_called()


def test_refresh_persists_encrypted_token_and_revocation_requires_reconnect(setup):
    _, _, _, _, account = setup
    with patch("outreach.gmail.Credentials.from_authorized_user_info") as factory:
        credential = factory.return_value
        credential.valid = False
        credential.token = "new-access"
        credential.to_json.return_value = json.dumps(
            {"refresh_token": "private-refresh", "token": "new-access"}
        )
        assert gmail.access_token(account) == "new-access"
        credential.refresh.assert_called_once()
        account.refresh_from_db()
        assert b"new-access" in gmail.token_cipher().decrypt(
            account.encrypted_credentials.encode()
        )
        credential.refresh.side_effect = RefreshError("private-provider-message")
        with pytest.raises(gmail.GmailUnavailableError, match="reconnect_required"):
            gmail.access_token(account)
        account.refresh_from_db()
        assert account.needs_reconnect


def test_provider_sends_only_one_exact_mime_message(setup):
    import base64
    from email import policy
    from email.parser import BytesParser

    user, _, candidate, draft, account = setup
    claim = gmail.claim_delivery(
        draft, user, gmail.confirmation_token(draft, account, user)
    )
    with patch("outreach.gmail.requests.Session") as factory:
        session = factory.return_value.__enter__.return_value
        session.post.return_value.status_code = 200
        session.post.return_value.json.return_value = {"id": "message"}
        assert gmail.provider_send("token", claim) == "message"
        assert session.post.call_count == 1
        raw = base64.urlsafe_b64decode(session.post.call_args.kwargs["json"]["raw"])
        message = BytesParser(policy=policy.default).parsebytes(raw)
        assert message["To"] == candidate.email
        assert message["From"] == account.email
        assert str(message["Subject"]) == draft.subject
        assert message.get_content().rstrip() == draft.body.rstrip()
        assert "internal recruiter" not in message.get_content().lower()


def test_new_decision_blocks_older_draft(setup):
    from matching.decisions import record_review_decision

    user, _, _, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)
    record_review_decision(
        assessment=draft.review_decision.assessment,
        user=user,
        decision="rejected",
        notes="New human decision",
    )
    with pytest.raises(ValidationError):
        gmail.claim_delivery(draft, user, token)
    assert not GmailDelivery.objects.exists()


def test_changes_during_refresh_prevent_send(setup):
    user, _, candidate, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)

    def refresh(_account):
        CandidateSource.objects.filter(candidate=candidate).update(
            contact_permission="withdrawn"
        )
        return "access"

    with (
        patch("outreach.gmail.access_token", side_effect=refresh),
        patch("outreach.gmail.provider_send") as send,
    ):
        result = gmail.send_draft(draft=draft, user=user, confirmation=token)
        assert result.status == "failed" and result.failure_code == "inputs_changed"
        send.assert_not_called()


def test_old_send_record_shows_original_draft_after_edit(client, setup):
    user, org, _, draft, account = setup
    token = gmail.confirmation_token(draft, account, user)
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", return_value="id"),
    ):
        gmail.send_draft(draft=draft, user=user, confirmation=token)
    edited = edit_outreach_draft(
        draft=draft, user=user, subject="Different subject", body="Different body"
    )
    client.force_login(user)
    response = client.get(send_url(org, edited))
    assert response.context["display_draft"] == draft
    assert draft.subject.encode() in response.content
    assert not response.context["ready"]


def test_gmail_status_is_visible_on_vacancy_email_list(setup):
    from outreach.preparation import vacancy_email_rows

    user, _, _, draft, account = setup
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", return_value="id"),
    ):
        gmail.send_draft(
            draft=draft,
            user=user,
            confirmation=gmail.confirmation_token(draft, account, user),
        )
    rows = vacancy_email_rows(
        vacancy=draft.shortlist_entry.match_run.requirements.vacancy, user=user
    )
    assert rows[0]["status"] == "Sent · accepted by Gmail"


def test_delivery_snapshot_and_terminal_result_cannot_be_rewritten(setup):
    user, _, _, draft, account = setup
    delivery = gmail.claim_delivery(
        draft, user, gmail.confirmation_token(draft, account, user)
    )
    delivery.recipient = "changed@example.test"
    with pytest.raises(ValidationError, match="immutable"):
        delivery.save()
    delivery.refresh_from_db()
    delivery.status = "unknown"
    delivery.save()
    delivery.status = "accepted"
    with pytest.raises(ValidationError, match="rewritten"):
        delivery.save()


def test_account_replaced_during_oauth_is_not_overwritten(setup):
    user, org, _, _, account = setup
    pending = {"generation": str(account.generation)}
    gmail.disconnect_account(org, user)
    with pytest.raises(ValidationError, match="changed"):
        gmail.save_connection(org, user, pending, "other@example.test", "encrypted")
    account.refresh_from_db()
    assert not account.is_active


def test_local_oauth_uri_not_allowed_in_production(setup, settings):
    assert gmail.configured()
    settings.IS_PRODUCTION = True
    assert not gmail.configured()
    settings.GMAIL_REDIRECT_URI = (
        "https://matcher.example.test/integrations/gmail/account/callback/"
    )
    assert gmail.configured()


def test_refresh_failure_never_calls_send_and_is_visible(setup):
    user, _, _, draft, account = setup
    with (
        patch(
            "outreach.gmail.access_token",
            side_effect=gmail.GmailUnavailableError("reconnect_required"),
        ),
        patch("outreach.gmail.provider_send") as send,
    ):
        delivery = gmail.send_draft(
            draft=draft,
            user=user,
            confirmation=gmail.confirmation_token(draft, account, user),
        )
        assert delivery.status == "failed"
        send.assert_not_called()
        account.refresh_from_db()
        assert account.needs_reconnect


def test_confirmation_cannot_be_used_by_another_authorized_recruiter(setup):
    from accounts.models import User

    user, org, _, draft, account = setup
    other = User.objects.create_user(username="second_sender", password="test-password")
    OrganizationMembership.objects.create(
        user=other, organization=org, role="recruiter"
    )
    with pytest.raises(ValidationError, match="changed"):
        gmail.claim_delivery(
            draft, other, gmail.confirmation_token(draft, account, user)
        )
    assert not GmailDelivery.objects.exists()


def test_exchange_requires_refresh_token_and_verified_email(setup):
    with patch("outreach.gmail.oauth_flow") as factory:
        flow = factory.return_value
        flow.credentials.refresh_token = None
        with pytest.raises(gmail.GmailUnavailableError, match="refresh_token_missing"):
            gmail.exchange_identity("code", "verifier")
        flow.credentials.refresh_token = "private-refresh"
        flow.credentials.token = "private-access"
        flow.credentials.to_json.return_value = '{"refresh_token":"private-refresh"}'
        flow.oauth2session.token = {"scope": gmail.SCOPES}
        with patch("outreach.gmail.requests.Session") as transport:
            session = transport.return_value.__enter__.return_value
            session.get.return_value.json.return_value = {
                "email": "sender@example.test",
                "email_verified": False,
            }
            with pytest.raises(
                gmail.GmailUnavailableError, match="identity_unverified"
            ):
                gmail.exchange_identity("code", "verifier")
            session.get.return_value.json.return_value["email_verified"] = True
            email, encrypted = gmail.exchange_identity("code", "verifier")
            assert email == "sender@example.test"
            assert "private-refresh" not in encrypted
            assert (
                "private-refresh"
                in gmail.token_cipher().decrypt(encrypted.encode()).decode()
            )
