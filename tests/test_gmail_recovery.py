from datetime import timedelta
from unittest.mock import patch

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone
from requests import HTTPError

from accounts.models import OrganizationMembership, User
from outreach import gmail
from outreach.models import GmailDelivery, GmailDeliveryResolution
from outreach.workflow import edit_outreach_draft
from tests.test_gmail_delivery import send_url
from tests.test_gmail_delivery import setup as setup

pytestmark = pytest.mark.django_db


def fail_first(setup, code="provider_rejected_403"):
    user, _, _, draft, account = setup
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch(
            "outreach.gmail.provider_send",
            side_effect=gmail.GmailUnavailableError(code),
        ),
    ):
        return gmail.send_draft(
            draft=draft,
            user=user,
            confirmation=gmail.confirmation_token(draft, account, user),
        )


def uncertain(setup, status="unknown", age=0):
    user, _, _, draft, account = setup
    item = gmail.claim_delivery(
        draft, user, gmail.confirmation_token(draft, account, user)
    )
    GmailDelivery.objects.filter(pk=item.pk).update(
        status=status,
        failure_code="send_unconfirmed" if status == "unknown" else "",
        created_at=timezone.now() - timedelta(minutes=age),
    )
    item.refresh_from_db()
    return item


def test_explicit_retry_adds_attempt_preserving_original_and_fences_old_token(
    client, setup
):
    user, org, _, draft, account = setup
    first_token = gmail.confirmation_token(draft, account, user)
    original = fail_first(setup)
    assert gmail.retry_allowed(original)
    client.force_login(user)
    response = client.get(send_url(org, draft))
    assert response.context["ready"] and response.context["is_retry"]
    assert b"Approve and retry email" in response.content
    second_token = response.context["confirmation"]
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", return_value="new-id") as send,
    ):
        assert (
            client.post(
                send_url(org, draft), {"action": "send", "confirmation": first_token}
            ).status_code
            == 400
        )
        send.assert_not_called()
        assert (
            client.post(
                send_url(org, draft), {"action": "send", "confirmation": second_token}
            ).status_code
            == 302
        )
        assert send.call_count == 1
        assert (
            client.post(
                send_url(org, draft), {"action": "send", "confirmation": second_token}
            ).status_code
            == 400
        )
        assert send.call_count == 1
    original.refresh_from_db()
    latest = gmail.delivery_for(draft)
    assert original.attempt == 1 and original.status == "failed"
    assert latest.attempt == 2 and latest.status == "accepted"
    assert not gmail.retry_allowed(latest)
    assert len(client.get(send_url(org, draft)).context["delivery_history"]) == 2


def test_retry_reviews_and_records_new_saved_version(setup):
    user, _, _, draft, account = setup
    first = fail_first(setup, "authorization_unavailable")
    edited = edit_outreach_draft(
        draft=draft, user=user, subject="Updated", body="Corrected message"
    )
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.provider_send", return_value="id"),
    ):
        second = gmail.send_draft(
            draft=edited,
            user=user,
            confirmation=gmail.confirmation_token(edited, account, user),
        )
    assert first.draft_id == draft.pk and second.draft_id == edited.pk
    assert second.attempt == 2


@pytest.mark.parametrize(
    "status,code",
    [
        ("unknown", "send_unconfirmed"),
        ("sending", ""),
        ("accepted", ""),
        ("failed", "provider_rejected"),
        ("failed", "unknown_code"),
    ],
)
def test_unconfirmed_accepted_and_legacy_ambiguous_failures_cannot_retry(
    setup, status, code
):
    item = uncertain(setup, status)
    GmailDelivery.objects.filter(pk=item.pk).update(failure_code=code)
    item.refresh_from_db()
    assert not gmail.retry_allowed(item)
    user, _, _, draft, account = setup
    with patch("outreach.gmail.provider_send") as send:
        with pytest.raises(ValidationError):
            gmail.send_draft(
                draft=draft,
                user=user,
                confirmation=gmail.confirmation_token(draft, account, user),
            )
        send.assert_not_called()


def test_rate_limit_wait_is_enforced_by_server(setup):
    item = fail_first(setup, "provider_rejected_429")
    assert item.retry_after is not None
    assert not gmail.retry_allowed(item)
    user, _, _, draft, account = setup
    with pytest.raises(ValidationError):
        gmail.claim_delivery(
            draft, user, gmail.confirmation_token(draft, account, user)
        )
    with patch(
        "outreach.gmail.timezone.now",
        return_value=item.retry_after + timedelta(seconds=1),
    ):
        assert gmail.retry_allowed(item)


def test_changed_contact_permission_still_blocks_retry(setup):
    from candidates.models import CandidateSource

    user, _, candidate, draft, account = setup
    fail_first(setup)
    CandidateSource.objects.filter(candidate=candidate).update(
        contact_permission="withdrawn"
    )
    with pytest.raises(ValidationError):
        gmail.claim_delivery(
            draft, user, gmail.confirmation_token(draft, account, user)
        )
    assert GmailDelivery.objects.count() == 1


def test_found_message_is_manual_resolution_without_rewriting_provider_or_sending(
    client, setup
):
    user, org, _, draft, _ = setup
    item = uncertain(setup)
    client.force_login(user)
    page = client.get(send_url(org, draft))
    token = page.context["resolution_confirmation"]
    with patch("outreach.gmail.provider_send") as send:
        response = client.post(
            send_url(org, draft),
            {
                "action": "resolve_sent",
                "resolution_confirmation": token,
                "resolution_notes": "Found matching recipient in Gmail Sent at 10:15.",
            },
        )
        assert response.status_code == 302
        send.assert_not_called()
    item.refresh_from_db()
    assert item.status == "unknown" and not item.provider_message_id
    assert item.status_label == "Sent · confirmed by recruiter"
    assert item.reconciliation.actor == user
    assert not gmail.retry_allowed(item)
    assert not client.get(send_url(org, draft)).context["ready"]
    with pytest.raises(ValidationError):
        gmail.reconcile_delivery(
            draft=draft,
            user=user,
            confirmation=token,
            outcome="sent",
            notes="Repeat check",
        )


def test_not_found_does_not_unlock_resend_and_later_found_appends_history(setup):
    user, _, _, draft, _ = setup
    item = uncertain(setup)
    first_token = gmail.resolution_token(item, user)
    first = gmail.reconcile_delivery(
        draft=draft,
        user=user,
        confirmation=first_token,
        outcome="not_found",
        notes="Checked sender Gmail Sent; no matching message visible.",
    )
    assert not gmail.retry_allowed(item)
    assert item.status_label == "Unconfirmed · checked in Gmail"
    with pytest.raises(ValidationError, match="history changed"):
        gmail.reconcile_delivery(
            draft=draft,
            user=user,
            confirmation=first_token,
            outcome="sent",
            notes="Message appeared later",
        )
    second = gmail.reconcile_delivery(
        draft=draft,
        user=user,
        confirmation=gmail.resolution_token(item, user),
        outcome="sent",
        notes="Matching message appeared in Gmail Sent later.",
    )
    assert first.sequence == 1 and second.sequence == 2
    assert GmailDeliveryResolution.objects.count() == 2
    first.notes = "Rewrite history"
    with pytest.raises(ValidationError, match="immutable"):
        first.save()


def test_processing_attempt_cannot_be_resolved_until_stale(setup):
    user, _, _, draft, _ = setup
    item = uncertain(setup, "sending")
    assert not gmail.can_reconcile(item)
    with pytest.raises(ValidationError, match="still processing"):
        gmail.reconcile_delivery(
            draft=draft,
            user=user,
            confirmation=gmail.resolution_token(item, user),
            outcome="sent",
            notes="Checked Gmail Sent",
        )
    GmailDelivery.objects.filter(pk=item.pk).update(
        created_at=timezone.now() - timedelta(minutes=11)
    )
    item.refresh_from_db()
    assert gmail.can_reconcile(item)
    gmail.reconcile_delivery(
        draft=draft,
        user=user,
        confirmation=gmail.resolution_token(item, user),
        outcome="not_found",
        notes="Still no match in Gmail Sent",
    )
    assert not gmail.retry_allowed(item)


def test_resolution_is_bound_to_actor_and_active_membership(setup):
    user, org, _, draft, _ = setup
    item = uncertain(setup)
    token = gmail.resolution_token(item, user)
    other = User.objects.create_user(
        username="other_reconciler", password="test-password"
    )
    OrganizationMembership.objects.create(
        user=other, organization=org, role="recruiter"
    )
    with pytest.raises(ValidationError, match="history changed"):
        gmail.reconcile_delivery(
            draft=draft,
            user=other,
            confirmation=token,
            outcome="sent",
            notes="Checked Gmail Sent",
        )
    OrganizationMembership.objects.filter(user=user, organization=org).update(
        is_active=False
    )
    with pytest.raises(PermissionDenied):
        gmail.reconcile_delivery(
            draft=draft,
            user=user,
            confirmation=token,
            outcome="sent",
            notes="Checked Gmail Sent",
        )
    assert not GmailDeliveryResolution.objects.exists()


def test_resolution_requires_internal_evidence_inline(client, setup):
    user, org, _, draft, _ = setup
    uncertain(setup)
    client.force_login(user)
    page = client.get(send_url(org, draft))
    response = client.post(
        send_url(org, draft),
        {
            "action": "resolve_sent",
            "resolution_confirmation": page.context["resolution_confirmation"],
            "resolution_notes": "",
        },
    )
    assert response.status_code == 400
    assert "Describe what you checked" in response.context["error"]
    assert not GmailDeliveryResolution.objects.exists()


def test_vacancy_email_status_uses_latest_attempt_and_manual_resolution(setup):
    from outreach.preparation import vacancy_email_rows

    user, _, _, draft, account = setup
    fail_first(setup)
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch(
            "outreach.gmail.provider_send",
            side_effect=HTTPError("private provider response"),
        ),
    ):
        latest = gmail.send_draft(
            draft=draft,
            user=user,
            confirmation=gmail.confirmation_token(draft, account, user),
        )
    gmail.reconcile_delivery(
        draft=draft,
        user=user,
        confirmation=gmail.resolution_token(latest, user),
        outcome="sent",
        notes="Found exact message in Gmail Sent",
    )
    rows = vacancy_email_rows(
        vacancy=draft.shortlist_entry.match_run.requirements.vacancy, user=user
    )
    assert rows[0]["gmail_delivery"].pk == latest.pk
    assert rows[0]["status"] == "Sent · confirmed by recruiter"


@pytest.mark.parametrize("http_status", [408, 500, 503])
def test_uncertain_http_errors_cannot_be_retried(setup, http_status):
    user, _, _, draft, account = setup
    with (
        patch("outreach.gmail.access_token", return_value="access"),
        patch("outreach.gmail.requests.Session") as transport,
    ):
        response = transport.return_value.__enter__.return_value.post.return_value
        response.status_code = http_status
        response.raise_for_status.side_effect = HTTPError("private provider body")
        item = gmail.send_draft(
            draft=draft,
            user=user,
            confirmation=gmail.confirmation_token(draft, account, user),
        )
    assert item.status == "unknown"
    assert item.failure_code == "send_unconfirmed"
    assert not gmail.retry_allowed(item)


@pytest.mark.django_db(transaction=True)
def test_migration_preserves_existing_single_attempt_record(setup):
    from django.db import connection

    user, _, _, draft, account = setup
    item = gmail.claim_delivery(
        draft, user, gmail.confirmation_token(draft, account, user)
    )
    identifier = item.pk
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    previous = [("outreach", "0004_gmailaccount_gmailaccountevent_gmaildelivery")]
    try:
        executor.migrate(previous)
        state = executor.loader.project_state(previous)
        old_model = state.apps.get_model("outreach", "GmailDelivery")
        assert (
            old_model.objects.get(pk=identifier).recipient == "controlled@example.test"
        )
        executor = MigrationExecutor(connection)
        executor.migrate(latest)
        restored = GmailDelivery.objects.get(pk=identifier)
        assert restored.attempt == 1 and restored.status == "sending"
        assert restored.recipient == "controlled@example.test"
    finally:
        MigrationExecutor(connection).migrate(latest)
