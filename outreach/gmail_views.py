"""Tenant-scoped account management and explicit send confirmation pages."""

import time

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.crypto import constant_time_compare
from django.views.decorators.debug import sensitive_variables
from django.views.decorators.http import require_GET, require_http_methods

from organizations.models import Organization
from organizations.permissions import (
    can_administer_organization,
    require_organization_admin,
)
from outreach import gmail
from outreach.gmail_test import _connection_error
from outreach.models import GmailAccount, GmailAccountEvent
from outreach.views import _organization_and_draft
from outreach.workflow import assess_email_app_eligibility


def _organization(request, slug):
    return get_object_or_404(Organization.objects.visible_to(request.user), slug=slug)


@login_required
@require_http_methods(["GET", "POST"])
@sensitive_variables()
def email_accounts(request, organization_slug):
    organization = _organization(request, organization_slug)
    administrator = can_administer_organization(request.user, organization)
    error = ""
    if request.method == "POST":
        require_organization_admin(request.user, organization)
        if request.POST.get("action") == "disconnect":
            gmail.disconnect_account(organization, request.user)
            request.session.pop("gmail_account_pending", None)
            return redirect(
                "outreach:email-accounts", organization_slug=organization.slug
            )
        if request.POST.get("action") == "connect" and gmail.configured():
            return redirect(gmail.start_connection(request, organization))
        error = "Gmail is not configured. Contact the application administrator."
    account = GmailAccount.objects.filter(organization=organization).first()
    return render(
        request,
        "outreach/email_accounts.html",
        {
            "organization": organization,
            "account": account,
            "administrator": administrator,
            "configured": gmail.configured(),
            "error": error,
            "notice": request.session.pop("gmail_account_notice", ""),
            "events": GmailAccountEvent.objects.filter(organization=organization)
            .select_related("actor")
            .order_by("-created_at", "-pk")[:20],
        },
    )


@login_required
@require_GET
@sensitive_variables()
def gmail_callback(request):
    if not gmail.configured():
        raise Http404
    pending = request.session.pop("gmail_account_pending", {})
    if (
        pending.get("user") != request.user.pk
        or time.time() - pending.get("created", 0) > 600
        or not pending.get("state")
        or not constant_time_compare(pending["state"], request.GET.get("state", ""))
    ):
        return render(request, "outreach/gmail_test_error.html", status=400)
    organization = _organization(request, pending["slug"])
    require_organization_admin(request.user, organization)
    if organization.pk != pending["organization"]:
        raise Http404
    try:
        if request.GET.get("error") or not request.GET.get("code"):
            raise gmail.GmailUnavailableError("authorization_declined")
        email, encrypted = gmail.exchange_identity(
            request.GET["code"], pending["verifier"]
        )
        gmail.save_connection(organization, request.user, pending, email, encrypted)
        notice = (
            "Gmail connected. Active recruiters in this organization "
            "can use this sender."
        )
    except PermissionDenied:
        raise
    except gmail.GmailUnavailableError as error:
        notice = {
            "refresh_token_missing": (
                "Google did not grant a persistent connection. "
                "Connect again and allow access."
            ),
            "permissions_missing": (
                "Allow email-sending and email-address permissions, then reconnect."
            ),
            "identity_unverified": "Google did not return a verified mailbox address.",
            "authorization_declined": (
                "Google authorization was cancelled. No account was changed."
            ),
        }.get(str(error), "Gmail could not connect. Try again.")
    except ValidationError:
        notice = (
            "The connection could not be saved. "
            "The mailbox may have changed; start again."
        )
    except Exception as error:
        notice = _connection_error(error, "persistent_connection")
    request.session["gmail_account_notice"] = notice
    return redirect("outreach:email-accounts", organization_slug=organization.slug)


@transaction.non_atomic_requests
@login_required
@require_http_methods(["GET", "POST"])
@sensitive_variables()
def gmail_send(request, organization_slug, draft_id):
    organization, draft = _organization_and_draft(request, organization_slug, draft_id)
    error = ""
    delivery = gmail.delivery_for(draft)
    if request.method == "POST" and request.POST.get("action") in {
        "resolve_sent",
        "resolve_not_found",
    }:
        try:
            gmail.reconcile_delivery(
                draft=draft,
                user=request.user,
                confirmation=request.POST.get("resolution_confirmation", ""),
                outcome="sent"
                if request.POST["action"] == "resolve_sent"
                else "not_found",
                notes=request.POST.get("resolution_notes", ""),
            )
        except ValidationError as exception:
            error = "; ".join(exception.messages)
        else:
            return redirect(
                "outreach:gmail-send",
                organization_slug=organization.slug,
                draft_id=draft.pk,
            )
    elif request.method == "POST":
        if request.POST.get("action") != "send":
            error = "Use the explicit Approve and send email button."
        else:
            try:
                gmail.send_draft(
                    draft=draft,
                    user=request.user,
                    confirmation=request.POST.get("confirmation", ""),
                )
            except ValidationError as exception:
                error = "; ".join(exception.messages)
            else:
                return redirect(
                    "outreach:gmail-send",
                    organization_slug=organization.slug,
                    draft_id=draft.pk,
                )
    account = gmail.account_for(organization)
    eligibility = assess_email_app_eligibility(draft=draft, user=request.user)
    delivery = gmail.delivery_for(draft)
    ready = bool(
        gmail.configured()
        and account
        and eligibility.can_proceed
        and (not delivery or gmail.retry_allowed(delivery))
    )
    return render(
        request,
        "outreach/gmail_send.html",
        {
            "organization": organization,
            "draft": draft,
            "candidate": draft.shortlist_entry.candidate,
            "display_draft": draft if ready or not delivery else delivery.draft,
            "account": account,
            "delivery": delivery,
            "error": error,
            "eligibility": eligibility,
            "ready": ready,
            "is_retry": bool(delivery and ready),
            "can_reconcile": gmail.can_reconcile(delivery),
            "resolution_confirmation": gmail.resolution_token(delivery, request.user)
            if gmail.can_reconcile(delivery)
            else "",
            "resolution_notes": request.POST.get("resolution_notes", ""),
            "resolution_error": request.POST.get("action")
            in {"resolve_sent", "resolve_not_found"},
            "delivery_history": draft.review_decision.gmail_deliveries.select_related(
                "actor", "draft"
            )
            .prefetch_related("resolutions__actor")
            .order_by("-attempt", "-pk"),
            "gmail_configured": gmail.configured(),
            "external_handoff": draft.manual_actions.exists(),
            "confirmation": gmail.confirmation_token(draft, account, request.user)
            if ready
            else "",
        },
        status=400 if error else 200,
    )
