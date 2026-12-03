"""Development-only, session-bound Gmail connection smoke test."""

import base64
import hashlib
import secrets
import time
from email.message import EmailMessage
from urllib.parse import urlsplit

from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables
from django.views.decorators.http import require_http_methods
from google.auth.transport.requests import AuthorizedSession
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from oauthlib.oauth2 import OAuth2Error
from requests import RequestException

from organizations.models import Organization

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/userinfo.email",
    "openid",
]
SESSION_KEY = "gmail_connection_test"


def _cipher():
    key = hashlib.sha256((settings.SECRET_KEY + ":gmail-test-v1").encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def _configured():
    parts = urlsplit(settings.GMAIL_TEST_REDIRECT_URI)
    return bool(
        settings.SESSION_ENGINE == "django.contrib.sessions.backends.db"
        and settings.GMAIL_TEST_CLIENT_ID
        and settings.GMAIL_TEST_CLIENT_SECRET
        and parts.scheme == "http"
        and parts.hostname in {"localhost", "127.0.0.1"}
        and parts.path == reverse("outreach:gmail-test-callback")
        and not parts.query
        and not parts.fragment
        and not parts.username
    )


def _flow(*, verifier):
    return Flow.from_client_config(
        {
            "web": {
                "client_id": settings.GMAIL_TEST_CLIENT_ID,
                "client_secret": settings.GMAIL_TEST_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/v2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
        redirect_uri=settings.GMAIL_TEST_REDIRECT_URI,
        code_verifier=verifier,
    )


def _organization(request, slug):
    if not settings.GMAIL_TEST_ENABLED or settings.IS_PRODUCTION:
        raise Http404
    return get_object_or_404(Organization.objects.visible_to(request.user), slug=slug)


def _connection(request, organization):
    value = request.session.get(SESSION_KEY, {})
    if (
        value.get("organization") != organization.pk
        or value.get("user") != request.user.pk
        or value.get("expires", 0) <= time.time()
    ):
        return None
    return value


@sensitive_variables()
def send_self_test(token, email):
    """One provider request; never automatically retry an ambiguous send."""
    message = EmailMessage()
    message["To"] = email
    message["Subject"] = "Candidate Matcher — Gmail connection test"
    message.set_content(
        "Your Gmail connection to Candidate Matcher works.\n\n"
        "This is a test message. No candidate information is included.\n"
    )
    with AuthorizedSession(Credentials(token=token)) as session:
        response = session.post(
            "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
            json={"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()},
            timeout=20,
        )
        response.raise_for_status()
        if not response.json().get("id"):
            raise ValueError("No provider message identifier")


@login_required
@require_http_methods(["GET", "POST"])
@sensitive_variables()
def gmail_test(request, organization_slug):
    organization = _organization(request, organization_slug)
    connection = _connection(request, organization)
    error = ""
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "disconnect":
            request.session.pop(SESSION_KEY, None)
            request.session.pop("gmail_test_pending", None)
            return redirect("outreach:gmail-test", organization_slug=organization.slug)
        if action == "connect" and _configured():
            verifier = secrets.token_urlsafe(64)
            flow = _flow(verifier=verifier)
            url, state = flow.authorization_url(
                access_type="online", prompt="select_account consent"
            )
            request.session.pop(SESSION_KEY, None)
            request.session["gmail_test_pending"] = {
                "state": state,
                "verifier": verifier,
                "organization": organization.pk,
                "slug": organization.slug,
                "user": request.user.pk,
                "created": time.time(),
            }
            return redirect(url)
        if action == "send" and connection:
            nonce = connection.pop("send_nonce", "")
            request.session[SESSION_KEY] = connection
            # Persist consumption before external I/O; refresh/back cannot resend.
            request.session.save()
            if nonce and constant_time_compare(nonce, request.POST.get("nonce", "")):
                try:
                    token = (
                        _cipher()
                        .decrypt(connection["token"].encode(), ttl=3600)
                        .decode()
                    )
                    send_self_test(token, connection["email"])
                    request.session["gmail_test_notice"] = (
                        "Gmail accepted the test message. Check Gmail; "
                        "inbox delivery is not confirmed by this screen."
                    )
                except Exception:
                    # Never display provider responses or credentials.
                    request.session["gmail_test_notice"] = (
                        "The send could not be confirmed. Check Gmail "
                        "before reconnecting "
                        "and sending another test; it may already have been sent."
                    )
                return redirect(
                    "outreach:gmail-test", organization_slug=organization.slug
                )
            error = (
                "This test action was already used or expired. Reconnect to test again."
            )
        else:
            error = "Connect Gmail first, or check the local Gmail settings."
    return render(
        request,
        "outreach/gmail_test.html",
        {
            "organization": organization,
            "connection": connection,
            "configured": _configured(),
            "error": error,
            "notice": request.session.pop("gmail_test_notice", ""),
            "redirect_uri": settings.GMAIL_TEST_REDIRECT_URI,
        },
    )


def _connection_error(error, stage):
    """Expose fixed diagnostic categories only, never exception/provider text."""
    if isinstance(error, OAuth2Error):
        code = getattr(error, "error", "")
        messages = {
            "invalid_client": (
                "Google rejected the OAuth client. Recheck client ID and secret "
                "from the same Web client in .env and restart Django."
            ),
            "invalid_grant": (
                "Google rejected the authorization code. Start Connect Gmail "
                "again; if repeated, check redirect URI and your computer clock."
            ),
            "redirect_uri_mismatch": (
                "Google rejected the redirect URI. Check the exact callback URL "
                "in the Web client and .env."
            ),
            "access_denied": (
                "Google authorization was declined. Start Connect Gmail "
                "and allow the required permissions."
            ),
        }
        if code in messages:
            return messages[code] + " Diagnostic: " + code + "."
    if isinstance(error, Warning) and hasattr(error, "new_scope"):
        return (
            "Google returned a different permission set than requested. "
            "Start Connect Gmail again and allow sending email and viewing your "
            "email address. Diagnostic: token_scope_changed."
        )
    if isinstance(error, RequestException):
        response = getattr(error, "response", None)
        status = getattr(response, "status_code", None)
        suffix = str(status) if isinstance(status, int) else "network"
        return (
            "Google could not complete the connection request. Check network access "
            "and try again. Diagnostic: " + stage + "_" + suffix + "."
        )
    if isinstance(error, ValidationError):
        return (
            "Google did not return a verified email address. "
            "Diagnostic: identity_unverified."
        )
    return (
        "Gmail could not connect. Check credentials and permissions, then retry. "
        "Diagnostic: " + stage + "_unexpected."
    )


@login_required
@require_http_methods(["GET"])
@sensitive_variables()
def gmail_test_callback(request):
    if not settings.GMAIL_TEST_ENABLED or settings.IS_PRODUCTION:
        raise Http404
    pending = request.session.pop("gmail_test_pending", {})
    if (
        pending.get("user") != request.user.pk
        or time.time() - pending.get("created", 0) > 600
        or not pending.get("state")
        or not constant_time_compare(pending["state"], request.GET.get("state", ""))
    ):
        return render(request, "outreach/gmail_test_error.html", status=400)
    organization = _organization(request, pending["slug"])
    if organization.pk != pending["organization"] or not _configured():
        raise Http404
    stage = "authorization"
    try:
        if request.GET.get("error") or not request.GET.get("code"):
            raise ValueError("Authorization declined")
        stage = "token_exchange"
        flow = _flow(verifier=pending["verifier"])
        flow.fetch_token(code=request.GET["code"], timeout=20)
        stage = "credentials"
        credentials = flow.credentials
        stage = "google_identity"
        with AuthorizedSession(credentials) as session:
            response = session.get(
                "https://openidconnect.googleapis.com/v1/userinfo", timeout=20
            )
            response.raise_for_status()
            identity = response.json()
        email = identity.get("email", "")
        validate_email(email)
        if identity.get("email_verified") is not True:
            raise ValidationError("Unverified email")
        stage = "session_storage"
        request.session[SESSION_KEY] = {
            "organization": organization.pk,
            "user": request.user.pk,
            "email": email,
            "token": _cipher().encrypt(credentials.token.encode()).decode(),
            "expires": min(
                float(flow.oauth2session.token["expires_at"]), time.time() + 3600
            ),
            "send_nonce": secrets.token_urlsafe(32),
        }
        request.session["gmail_test_notice"] = (
            "Gmail connected. No email has been sent."
        )
    except Exception as error:
        request.session.pop(SESSION_KEY, None)
        request.session["gmail_test_notice"] = _connection_error(error, stage)
    return redirect("outreach:gmail-test", organization_slug=organization.slug)
