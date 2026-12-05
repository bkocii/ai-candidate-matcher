"""Organization Gmail adapter and explicit exact-draft delivery boundary."""

import base64
import hashlib
import json
import secrets
import time
import uuid
from datetime import timedelta
from email.message import EmailMessage
from urllib.parse import urlsplit

import requests
from cryptography.fernet import Fernet
from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow

from candidates.models import Candidate
from organizations.models import Organization
from organizations.permissions import require_organization_object_access
from outreach.gmail_test import SCOPES
from outreach.models import (
    GmailAccount,
    GmailAccountEvent,
    GmailDelivery,
    GmailDeliveryResolution,
    OutreachDraftApproval,
)
from outreach.workflow import _load_locked_draft, assess_email_app_eligibility


class GmailUnavailableError(Exception):
    """Fixed safe failure code only; never carry a provider response."""


def token_cipher():
    return Fernet(settings.GMAIL_TOKEN_ENCRYPTION_KEY.encode())


def configured():
    if not settings.GMAIL_ENABLED:
        return False
    try:
        token_cipher()
        uri = urlsplit(settings.GMAIL_REDIRECT_URI)
        return bool(
            settings.GMAIL_CLIENT_ID
            and settings.GMAIL_CLIENT_SECRET
            and uri.hostname
            and uri.path == reverse("outreach:gmail-callback")
            and not (uri.query or uri.fragment or uri.username or uri.password)
            and (
                uri.scheme == "https"
                or (
                    not settings.IS_PRODUCTION
                    and uri.scheme == "http"
                    and uri.hostname in {"127.0.0.1", "localhost"}
                )
            )
        )
    except (ValueError, TypeError):
        return False


def oauth_flow(verifier):
    return Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GMAIL_CLIENT_ID,
                "client_secret": settings.GMAIL_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/v2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
        redirect_uri=settings.GMAIL_REDIRECT_URI,
        code_verifier=verifier,
    )


def start_connection(request, organization):
    verifier = secrets.token_urlsafe(64)
    flow = oauth_flow(verifier)
    url, state = flow.authorization_url(
        access_type="offline", prompt="select_account consent"
    )
    existing = GmailAccount.objects.filter(organization=organization).first()
    request.session["gmail_account_pending"] = {
        "state": state,
        "verifier": verifier,
        "user": request.user.pk,
        "organization": organization.pk,
        "slug": organization.slug,
        "created": time.time(),
        "generation": str(existing.generation) if existing else "",
    }
    return url


@sensitive_variables()
def exchange_identity(code, verifier):
    flow = oauth_flow(verifier)
    flow.fetch_token(code=code, timeout=20)
    credentials = flow.credentials
    if not credentials.refresh_token:
        raise GmailUnavailableError("refresh_token_missing")
    granted = set(flow.oauth2session.token.get("scope", SCOPES))
    if isinstance(flow.oauth2session.token.get("scope"), str):
        granted = set(flow.oauth2session.token["scope"].split())
    if not set(SCOPES).issubset(granted):
        raise GmailUnavailableError("permissions_missing")
    with requests.Session() as session:
        response = session.get(
            "https://openidconnect.googleapis.com/v1/userinfo",
            headers={"Authorization": "Bearer " + credentials.token},
            timeout=20,
        )
        response.raise_for_status()
        identity = response.json()
    email = identity.get("email", "")
    validate_email(email)
    if identity.get("email_verified") is not True:
        raise GmailUnavailableError("identity_unverified")
    return email, token_cipher().encrypt(credentials.to_json().encode()).decode()


@transaction.atomic
def save_connection(organization, user, pending, email, encrypted):
    from organizations.permissions import require_organization_admin

    Organization.objects.select_for_update().get(pk=organization.pk)
    require_organization_admin(user, organization)
    existing = GmailAccount.objects.filter(organization=organization).first()
    if (str(existing.generation) if existing else "") != pending["generation"]:
        raise ValidationError("The mailbox changed during connection. Start again.")
    account, _ = GmailAccount.objects.update_or_create(
        organization=organization,
        defaults={
            "email": email,
            "encrypted_credentials": encrypted,
            "generation": uuid.uuid4(),
            "is_active": True,
            "needs_reconnect": False,
            "connected_by": user,
        },
    )
    GmailAccountEvent.objects.create(
        organization=organization, actor=user, action="connected"
    )
    return account


@transaction.atomic
def disconnect_account(organization, user):
    from organizations.permissions import require_organization_admin

    Organization.objects.select_for_update().get(pk=organization.pk)
    require_organization_admin(user, organization)
    GmailAccount.objects.get_or_create(
        organization=organization,
        defaults={"email": "", "generation": uuid.uuid4(), "is_active": False},
    )
    GmailAccount.objects.filter(organization=organization).update(
        encrypted_credentials="",
        is_active=False,
        needs_reconnect=False,
        generation=uuid.uuid4(),
        updated_at=timezone.now(),
    )
    GmailAccountEvent.objects.create(
        organization=organization, actor=user, action="disconnected"
    )


def account_for(organization):
    return GmailAccount.objects.filter(
        organization=organization, is_active=True, needs_reconnect=False
    ).first()


def delivery_for(draft):
    return (
        GmailDelivery.objects.filter(decision_id=draft.review_decision_id)
        .order_by("-attempt", "-pk")
        .first()
    )


def confirmation_values(draft, account, user):
    previous = delivery_for(draft)
    return {
        "previous_attempt": previous.pk if previous else 0,
        "draft": draft.pk,
        "decision": draft.review_decision_id,
        "organization": draft.organization.pk,
        "user": user.pk,
        "recipient": Candidate.objects.get(
            pk=draft.shortlist_entry.candidate_id
        ).email.strip(),
        "sender": account.email,
        "generation": str(account.generation),
        "content": hashlib.sha256(
            (draft.subject + "\0" + draft.body).encode()
        ).hexdigest(),
    }


def confirmation_token(draft, account, user):
    return signing.dumps(
        confirmation_values(draft, account, user), salt="gmail-send-v1"
    )


@transaction.atomic
@sensitive_variables()
def claim_delivery(draft, user, confirmation):
    require_organization_object_access(user, draft)
    Organization.objects.select_for_update().get(pk=draft.organization.pk)
    draft = _load_locked_draft(draft)
    eligibility = assess_email_app_eligibility(draft=draft, user=user)
    if not eligibility.can_proceed:
        raise ValidationError(eligibility.reason)
    account = account_for(draft.organization)
    if not configured() or not account:
        raise ValidationError(
            "Ask an administrator to connect the organization Gmail account."
        )
    try:
        values = signing.loads(confirmation, salt="gmail-send-v1", max_age=600)
    except signing.BadSignature:
        raise ValidationError(
            "The send confirmation expired. Review the email again."
        ) from None
    if values != confirmation_values(draft, account, user):
        raise ValidationError(
            "The recipient, sender or draft changed. Review the email again."
        )
    validate_email(values["recipient"])
    previous = delivery_for(draft)
    if previous and not retry_allowed(previous):
        raise ValidationError(
            "A send attempt already exists and cannot be retried. Check its history."
        )
    OutreachDraftApproval.objects.get_or_create(
        draft=draft,
        defaults={
            "notes": "Approved the exact saved email through explicit Gmail send.",
            "contact_permission_confirmed": True,
            "approved_by": user,
        },
    )
    return GmailDelivery.objects.create(
        decision=draft.review_decision,
        attempt=previous.attempt + 1 if previous else 1,
        draft=draft,
        actor=user,
        sender=account.email,
        recipient=values["recipient"],
        account_generation=account.generation,
    )


class BoundedRefreshRequest(Request):
    def __call__(self, *args, **kwargs):
        kwargs["timeout"] = 20
        return super().__call__(*args, **kwargs)


@sensitive_variables()
def access_token(account):
    try:
        info = json.loads(
            token_cipher().decrypt(account.encrypted_credentials.encode())
        )
        # OAuth client configuration comes from the current platform settings.
        info.update(
            client_id=settings.GMAIL_CLIENT_ID,
            client_secret=settings.GMAIL_CLIENT_SECRET,
            token_uri="https://oauth2.googleapis.com/token",
        )
        credentials = Credentials.from_authorized_user_info(info, scopes=SCOPES)
        if not credentials.valid:
            credentials.refresh(BoundedRefreshRequest())
            encrypted = token_cipher().encrypt(credentials.to_json().encode()).decode()
            GmailAccount.objects.filter(
                pk=account.pk, generation=account.generation, is_active=True
            ).update(encrypted_credentials=encrypted, updated_at=timezone.now())
        return credentials.token
    except RefreshError:
        GmailAccount.objects.filter(
            pk=account.pk, generation=account.generation
        ).update(needs_reconnect=True, updated_at=timezone.now())
        raise GmailUnavailableError("reconnect_required") from None
    except Exception:
        raise GmailUnavailableError("authorization_unavailable") from None


@sensitive_variables()
def provider_send(token, delivery):
    message = EmailMessage()
    message["From"] = delivery.sender
    message["To"] = delivery.recipient
    message["Subject"] = delivery.draft.subject
    message.set_content(delivery.draft.body)
    # requests.Session has no automatic status/transport retries. Do not use
    # AuthorizedSession: its 401 refresh/replay is unsafe for ambiguous sends.
    with requests.Session() as session:
        response = session.post(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            headers={"Authorization": "Bearer " + token},
            json={"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()},
            timeout=20,
        )
        if response.status_code in {400, 401, 403, 404, 429}:
            code = (
                "reconnect_required"
                if response.status_code == 401
                else f"provider_rejected_{response.status_code}"
            )
            raise GmailUnavailableError(code)
        response.raise_for_status()
        message_id = response.json().get("id")
        if not isinstance(message_id, str) or not message_id or len(message_id) > 255:
            raise ValueError("No provider identifier")
        return message_id


@sensitive_variables()
def send_draft(*, draft, user, confirmation):
    try:
        delivery = claim_delivery(draft, user, confirmation)
    except IntegrityError:
        raise ValidationError(
            "A send attempt already exists. Check its history."
        ) from None
    try:
        account = account_for(draft.organization)
        if not account or account.generation != delivery.account_generation:
            raise GmailUnavailableError("mailbox_changed")
        token = access_token(account)
        # Refresh may take time. Recheck live permissions/currentness before I/O.
        draft = type(draft).objects.get(pk=draft.pk)
        user.refresh_from_db(fields=["is_active"])
        eligibility = assess_email_app_eligibility(draft=draft, user=user)
        if (
            not eligibility.can_proceed
            or draft.shortlist_entry.candidate.email.strip() != delivery.recipient
        ):
            raise GmailUnavailableError("inputs_changed")
        current = account_for(draft.organization)
        if not current or current.generation != delivery.account_generation:
            raise GmailUnavailableError("mailbox_changed")
        delivery.provider_message_id = provider_send(token, delivery)
        delivery.status = GmailDelivery.Status.ACCEPTED
    except GmailUnavailableError as error:
        delivery.status = GmailDelivery.Status.FAILED
        delivery.failure_code = str(error)
        if str(error) == "reconnect_required":
            GmailAccount.objects.filter(
                organization=draft.organization, generation=delivery.account_generation
            ).update(needs_reconnect=True, updated_at=timezone.now())
    except Exception:
        delivery.status = GmailDelivery.Status.UNKNOWN
        delivery.failure_code = "send_unconfirmed"
    if delivery.failure_code == "provider_rejected_429":
        delivery.retry_after = timezone.now() + timedelta(seconds=60)
    delivery.completed_at = timezone.now()
    delivery.save(
        update_fields=[
            "status",
            "failure_code",
            "provider_message_id",
            "completed_at",
            "retry_after",
        ]
    )
    return delivery


SAFE_RETRY_CODES = {
    "reconnect_required",
    "authorization_unavailable",
    "mailbox_changed",
    "inputs_changed",
    "provider_rejected_400",
    "provider_rejected_403",
    "provider_rejected_404",
    "provider_rejected_429",
}


def retry_allowed(delivery):
    return bool(
        delivery.status == GmailDelivery.Status.FAILED
        and delivery.failure_code in SAFE_RETRY_CODES
        and not delivery.provider_message_id
        and not GmailDelivery.objects.filter(
            decision_id=delivery.decision_id, status=GmailDelivery.Status.ACCEPTED
        ).exists()
        and not GmailDeliveryResolution.objects.filter(
            delivery__decision_id=delivery.decision_id, outcome="sent"
        ).exists()
        and (delivery.retry_after is None or delivery.retry_after <= timezone.now())
    )


def can_reconcile(delivery):
    if not delivery or delivery.resolutions.filter(outcome="sent").exists():
        return False
    return bool(
        delivery.status == GmailDelivery.Status.UNKNOWN
        or (
            delivery.status == GmailDelivery.Status.FAILED
            and delivery.failure_code not in SAFE_RETRY_CODES
        )
        or (
            delivery.status == GmailDelivery.Status.SENDING
            and delivery.created_at <= timezone.now() - timedelta(minutes=10)
        )
    )


def resolution_values(delivery, user):
    last = delivery.reconciliation
    return {
        "delivery": delivery.pk,
        "user": user.pk,
        "organization": delivery.draft.organization.pk,
        "revision": last.pk if last else 0,
    }


def resolution_token(delivery, user):
    return signing.dumps(resolution_values(delivery, user), salt="gmail-resolution-v1")


@transaction.atomic
@sensitive_variables()
def reconcile_delivery(*, draft, user, confirmation, outcome, notes):
    require_organization_object_access(user, draft)
    Organization.objects.select_for_update().get(pk=draft.organization.pk)
    delivery = delivery_for(draft)
    if not can_reconcile(delivery):
        raise ValidationError(
            "This attempt is already resolved or is still processing."
        )
    try:
        values = signing.loads(confirmation, salt="gmail-resolution-v1", max_age=600)
    except signing.BadSignature:
        raise ValidationError(
            "The outcome confirmation expired. Reload and check again."
        ) from None
    if values != resolution_values(delivery, user):
        raise ValidationError(
            "The attempt or its history changed. Reload before recording the outcome."
        )
    if outcome not in GmailDeliveryResolution.Outcome.values:
        raise ValidationError("Select a supported Gmail check result.")
    notes = notes.strip()
    if len(notes) < 5 or len(notes) > 1000:
        raise ValidationError("Describe what you checked in 5–1,000 characters.")
    last = delivery.reconciliation
    return GmailDeliveryResolution.objects.create(
        delivery=delivery,
        sequence=last.sequence + 1 if last else 1,
        actor=user,
        outcome=outcome,
        notes=notes,
    )
