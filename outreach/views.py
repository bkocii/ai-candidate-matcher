from urllib.parse import quote, urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST

from ai_gateway import AIGatewayError
from matching.models import ReviewDecision
from operations.models import BackgroundJob
from organizations.models import Organization
from outreach.forms import (
    DecisionEmailGenerationForm,
    OutreachDraftApprovalForm,
    OutreachDraftEditForm,
)
from outreach.generation import generate_outreach_draft
from outreach.models import OutreachDraft, OutreachDraftAction
from outreach.workflow import (
    approve_outreach_draft,
    assess_contact_permission,
    assess_draft_edit_eligibility,
    assess_email_app_eligibility,
    assess_manual_action_eligibility,
    edit_outreach_draft,
    record_outreach_draft_action,
)


def _organization_and_draft(request, organization_slug: str, draft_id: int):
    organization = get_object_or_404(
        Organization.objects.visible_to(request.user),
        slug=organization_slug,
    )
    draft = get_object_or_404(
        OutreachDraft.objects.for_organization(organization).select_related(
            "created_by",
            "parent_draft",
            "review_decision__assessment",
            "shortlist_entry__candidate",
            "shortlist_entry__match_run__requirements__vacancy",
        ),
        pk=draft_id,
        shortlist_entry__match_run__requirements__vacancy__deleted_at__isnull=True,
    )
    return organization, draft


def _validation_message(error: ValidationError) -> str:
    return "; ".join(error.messages)


@login_required
@require_POST
def outreach_draft_generate(request, organization_slug: str, decision_id: int):
    organization = get_object_or_404(
        Organization.objects.visible_to(request.user),
        slug=organization_slug,
    )
    decision = get_object_or_404(
        ReviewDecision.objects.for_organization(organization).select_related(
            "assessment",
            "shortlist_entry__match_run__requirements__vacancy",
        ),
        pk=decision_id,
        shortlist_entry__match_run__requirements__vacancy__deleted_at__isnull=True,
    )
    form = DecisionEmailGenerationForm(request.POST, decision=decision)
    if not form.is_valid():
        messages.error(request, "Check the optional email details and try again.")
        return redirect(
            "matching:assessment-review-detail",
            organization_slug=organization.slug,
            assessment_id=decision.assessment_id,
        )
    candidate = decision.shortlist_entry.candidate
    contact_eligibility = assess_contact_permission(
        candidate=candidate,
        vacancy=decision.shortlist_entry.match_run.requirements.vacancy,
    )
    if not candidate.email.strip():
        messages.error(
            request,
            "Add the candidate's email address before preparing an email draft.",
        )
        return redirect(
            "matching:assessment-review-detail",
            organization_slug=organization.slug,
            assessment_id=decision.assessment_id,
        )
    if not contact_eligibility.can_proceed:
        messages.error(request, contact_eligibility.reason)
        return redirect(
            "matching:assessment-review-detail",
            organization_slug=organization.slug,
            assessment_id=decision.assessment_id,
        )
    try:
        result = generate_outreach_draft(
            decision=decision,
            user=request.user,
            candidate_facing_guidance=form.cleaned_data["candidate_facing_guidance"],
            follow_up_date=(
                form.cleaned_data.get("follow_up_date").isoformat()
                if form.cleaned_data.get("follow_up_date")
                else ""
            ),
        )
    except (AIGatewayError, ValidationError) as error:
        public_message = (
            "; ".join(error.messages)
            if isinstance(error, ValidationError)
            else str(error)
        )
        messages.error(request, public_message)
        return redirect(
            "matching:assessment-review-detail",
            organization_slug=organization.slug,
            assessment_id=decision.assessment_id,
        )
    messages.success(
        request,
        f"Email draft version {result.draft.version} was generated for review.",
    )
    return redirect(
        "outreach:outreach-draft-detail",
        organization_slug=organization.slug,
        draft_id=result.draft.pk,
    )


@login_required
def outreach_draft_detail(request, organization_slug: str, draft_id: int):
    organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    history = (
        OutreachDraft.objects.for_organization(organization)
        .filter(shortlist_entry=draft.shortlist_entry)
        .select_related(
            "created_by",
            "review_decision",
            "final_approval__approved_by",
        )
    )
    approval = getattr(draft, "final_approval", None)
    action_history = list(
        OutreachDraftAction.objects.for_organization(organization)
        .filter(draft=draft)
        .select_related("actor")
    )
    edit_eligibility = assess_draft_edit_eligibility(
        draft=draft,
        user=request.user,
    )
    action_eligibility = assess_manual_action_eligibility(
        draft=draft,
        user=request.user,
    )
    email_app_eligibility = assess_email_app_eligibility(
        draft=draft,
        user=request.user,
    )
    contact_eligibility = assess_contact_permission(
        candidate=draft.shortlist_entry.candidate,
        vacancy=draft.shortlist_entry.match_run.requirements.vacancy,
    )
    candidate_sources = list(draft.shortlist_entry.candidate.sources.all())
    lawful_basis_summary = ", ".join(
        dict.fromkeys(source.recruiter_lawful_basis for source in candidate_sources)
    )
    consent_summary = ", ".join(
        dict.fromkeys(source.recruiter_consent_status for source in candidate_sources)
    )
    from outreach import gmail

    response = render(
        request,
        "outreach/outreach_draft_detail.html",
        {
            "organization": organization,
            "draft": draft,
            "history": history,
            "candidate": draft.shortlist_entry.candidate,
            "vacancy": draft.shortlist_entry.match_run.requirements.vacancy,
            "candidate_sources": candidate_sources,
            "approval": approval,
            "edit_form": OutreachDraftEditForm(
                initial={"subject": draft.subject, "body": draft.body}
            ),
            "action_history": action_history,
            "edit_eligibility": edit_eligibility,
            "action_eligibility": action_eligibility,
            "email_app_eligibility": email_app_eligibility,
            "gmail_enabled": gmail.configured(),
            "gmail_delivery": gmail.delivery_for(draft),
            "contact_eligibility": contact_eligibility,
            "lawful_basis_summary": lawful_basis_summary,
            "consent_summary": consent_summary,
            "composer_focus": (
                request.GET.get("prepared") == "1"
                or request.GET.get("edited") == str(draft.version)
            ),
        },
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
def outreach_draft_edit(request, organization_slug: str, draft_id: int):
    organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    eligibility = assess_draft_edit_eligibility(draft=draft, user=request.user)
    if not eligibility.can_proceed:
        messages.error(request, eligibility.reason)
        return redirect(
            "outreach:outreach-draft-detail",
            organization_slug=organization.slug,
            draft_id=draft.pk,
        )
    form = OutreachDraftEditForm(
        request.POST or None,
        initial={"subject": draft.subject, "body": draft.body},
    )
    if request.method == "POST" and form.is_valid():
        try:
            edited = edit_outreach_draft(
                draft=draft,
                user=request.user,
                subject=form.cleaned_data["subject"],
                body=form.cleaned_data["body"],
            )
        except ValidationError as error:
            form.add_error(None, _validation_message(error))
        else:
            messages.success(
                request,
                f"Outreach draft version {edited.version} was saved for final review.",
            )
            detail_url = reverse(
                "outreach:outreach-draft-detail",
                args=[organization.slug, edited.pk],
            )
            return redirect(f"{detail_url}?edited={edited.version}#email-composer")
    response = render(
        request,
        "outreach/outreach_draft_form.html",
        {
            "organization": organization,
            "draft": draft,
            "form": form,
            "candidate": draft.shortlist_entry.candidate,
            "vacancy": draft.shortlist_entry.match_run.requirements.vacancy,
        },
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def outreach_draft_approve(request, organization_slug: str, draft_id: int):
    organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    form = OutreachDraftApprovalForm(request.POST)
    if not form.is_valid():
        messages.error(
            request,
            "Record final approval notes and confirm the source, consent when "
            "required, and allowed contact.",
        )
    else:
        try:
            approve_outreach_draft(
                draft=draft,
                user=request.user,
                notes=form.cleaned_data["notes"],
                contact_permission_confirmed=form.cleaned_data[
                    "contact_permission_confirmed"
                ],
            )
        except ValidationError as error:
            messages.error(request, _validation_message(error))
        else:
            messages.success(
                request,
                f"Draft version {draft.version} received final approval. Nothing "
                "was sent.",
            )
    return redirect(
        "outreach:outreach-draft-detail",
        organization_slug=organization.slug,
        draft_id=draft.pk,
    )


@login_required
@require_POST
def outreach_draft_copy(request, organization_slug: str, draft_id: int):
    _organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    try:
        record_outreach_draft_action(
            draft=draft,
            user=request.user,
            action_type=OutreachDraftAction.ActionType.COPY,
        )
    except ValidationError as error:
        response = JsonResponse({"error": _validation_message(error)}, status=400)
    else:
        response = JsonResponse(
            {
                "recorded": True,
                "copy_text": f"Subject: {draft.subject}\n\n{draft.body}",
            }
        )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def outreach_draft_email_app(request, organization_slug: str, draft_id: int):
    _organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    try:
        record_outreach_draft_action(
            draft=draft,
            user=request.user,
            action_type=OutreachDraftAction.ActionType.EMAIL_APP,
        )
    except ValidationError as error:
        response = JsonResponse({"error": _validation_message(error)}, status=400)
    else:
        recipient = quote(draft.shortlist_entry.candidate.email, safe="@._+-")
        query = urlencode(
            {"subject": draft.subject, "body": draft.body},
            quote_via=quote,
        )
        response = JsonResponse(
            {
                "recorded": True,
                "mailto_url": f"mailto:{recipient}?{query}",
            }
        )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def outreach_draft_export(request, organization_slug: str, draft_id: int):
    organization, draft = _organization_and_draft(
        request,
        organization_slug,
        draft_id,
    )
    try:
        record_outreach_draft_action(
            draft=draft,
            user=request.user,
            action_type=OutreachDraftAction.ActionType.EXPORT,
        )
    except ValidationError as error:
        messages.error(request, _validation_message(error))
        return redirect(
            "outreach:outreach-draft-detail",
            organization_slug=organization.slug,
            draft_id=draft.pk,
        )
    content = f"Subject: {draft.subject}\n\n{draft.body}\n"
    response = HttpResponse(content, content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = (
        f'attachment; filename="outreach-draft-{draft.pk}-v{draft.version}.txt"'
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_http_methods(["GET", "POST"])
def vacancy_emails(request, organization_slug: str, vacancy_id: int):
    from outreach.forms import VacancyEmailPreparationForm
    from outreach.preparation import queue_vacancy_emails, vacancy_email_rows
    from vacancies.models import Vacancy

    organization = get_object_or_404(
        Organization.objects.visible_to(request.user), slug=organization_slug
    )
    vacancy = get_object_or_404(
        Vacancy.objects.for_organization(organization).active(), pk=vacancy_id
    )
    complete_rows = vacancy_email_rows(
        vacancy=vacancy, user=request.user, include_history=True
    )
    all_rows = [row for row in complete_rows if not row["historical"]]
    historical_rows = [
        row
        for row in complete_rows
        if row["historical"] and (row["draft"] or row["previous_draft"])
    ]
    group = request.GET.get("group", "all")
    if group not in {"all", "approved", "rejected", "revisit"}:
        group = "all"
    rows = [
        row for row in all_rows if group == "all" or row["decision"].decision == group
    ]
    initial = {}
    selected = request.GET.get("decision")
    if selected and any(
        str(row["decision"].pk) == selected and row["can_prepare"] for row in rows
    ):
        initial["decisions"] = [selected]
    form = VacancyEmailPreparationForm(
        request.POST if request.method == "POST" else None, rows=rows, initial=initial
    )
    if request.method == "POST" and form.is_valid():
        try:
            date = form.cleaned_data["follow_up_date"]
            queue_vacancy_emails(
                vacancy=vacancy,
                user=request.user,
                decision_ids=[int(pk) for pk in form.cleaned_data["decisions"]],
                guidance=form.cleaned_data["candidate_facing_guidance"],
                follow_up_date=date.isoformat() if date else "",
            )
        except ValidationError as error:
            form.add_error(None, _validation_message(error))
        else:
            messages.success(
                request,
                "Email preparation queued. Review each draft before approving it. "
                "Nothing has been sent.",
            )
            return redirect(
                reverse("outreach:vacancy-emails", args=[organization.slug, vacancy.pk])
                + (f"?group={group}" if group != "all" else "")
            )
    jobs = BackgroundJob.objects.for_organization(organization).filter(
        workflow=BackgroundJob.Workflow.VACANCY_EMAIL_BATCH,
        scope_type=BackgroundJob.ScopeType.VACANCY,
        scope_id=vacancy.pk,
    )[:5]
    response = render(
        request,
        "outreach/vacancy_emails.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "email_rows": rows,
            "historical_email_rows": historical_rows,
            "email_group": group,
            "email_groups": [
                {
                    "key": key,
                    "label": label,
                    "count": sum(
                        key == "all" or row["decision"].decision == key
                        for row in all_rows
                    ),
                }
                for key, label in [
                    ("all", "All decisions"),
                    ("approved", "Approved"),
                    ("rejected", "Rejected"),
                    ("revisit", "Revisit later"),
                ]
            ],
            "form": form,
            "email_processing": any(row["processing"] for row in rows),
            "email_jobs": jobs,
        },
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_http_methods(["GET"])
def organization_emails(request, organization_slug: str):
    from vacancies.models import Vacancy

    organization = get_object_or_404(
        Organization.objects.visible_to(request.user), slug=organization_slug
    )
    vacancies = (
        Vacancy.objects.for_organization(organization)
        .active()
        .filter(requirement_versions__match_assessments__review_decisions__isnull=False)
        .distinct()
        .order_by("title", "id")
    )
    return render(
        request,
        "outreach/organization_emails.html",
        {
            "organization": organization,
            "email_vacancies": vacancies,
        },
    )
