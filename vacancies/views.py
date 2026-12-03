from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from ai_gateway import AIGatewayError
from candidates.models import Candidate
from matching.automation import refresh_vacancy_shortlist
from matching.evaluation import FilterOutcome, filter_candidates
from matching.forms import HardConstraintRuleForm, hard_constraint_values_from_form
from matching.models import MatchRun
from matching.services import (
    create_hard_constraint_rule,
    sync_structured_eligibility_rules,
)
from matching.staleness import assess_match_run_staleness
from matching.vacancy_reviews import vacancy_decision_states
from operations.models import BackgroundJob, BackgroundTask
from organizations.models import ClientCompany, Organization
from organizations.permissions import can_administer_organization
from vacancies.ai_extraction import extract_vacancy_requirements
from vacancies.forms import (
    VacancyCreateForm,
    VacancyEditForm,
    VacancyRequirementsForm,
    VacancyRequirementsReviewForm,
    eligibility_values_from_form,
    requirements_values_from_form,
    review_eligibility_values_from_form,
    review_requirements_values_from_form,
    vacancy_edit_values_from_form,
    vacancy_source_provenance_from_form,
    vacancy_values_from_form,
)
from vacancies.models import Vacancy, VacancyRequirements
from vacancies.services import (
    available_vacancy_status_transitions,
    change_vacancy_status,
    confirm_requirements_and_open_vacancy,
    confirm_requirements_draft,
    create_next_requirements_draft,
    create_vacancy_with_requirements,
    delete_vacancy,
    update_requirements_draft,
    update_vacancy_details,
)


def _visible_organization(request, organization_slug: str) -> Organization:
    return get_object_or_404(
        Organization.objects.visible_to(request.user),
        slug=organization_slug,
    )


def _visible_vacancy(organization: Organization, vacancy_id: int) -> Vacancy:
    return get_object_or_404(
        Vacancy.objects.for_organization(organization).active(),
        pk=vacancy_id,
    )


def _visible_requirements(
    organization: Organization,
    vacancy: Vacancy,
    requirements_id: int,
) -> VacancyRequirements:
    return get_object_or_404(
        VacancyRequirements.objects.for_organization(organization),
        vacancy=vacancy,
        pk=requirements_id,
    )


def _requested_active_client(
    request, organization: Organization
) -> ClientCompany | None:
    company_id = request.GET.get("client_company")
    if not company_id:
        return None
    return (
        ClientCompany.objects.for_organization(organization)
        .filter(pk=company_id, is_active=True)
        .first()
    )


def _add_client_url(request, organization: Organization) -> str:
    path = reverse("organizations:client-company-create", args=[organization.slug])
    return f"{path}?{urlencode({'next': request.get_full_path()})}"


@login_required
def vacancy_list(request, organization_slug: str):
    organization = _visible_organization(request, organization_slug)
    vacancies = (
        Vacancy.objects.for_organization(organization)
        .active()
        .select_related("client_company")
        .order_by("-created_at", "id")
    )
    page = Paginator(vacancies, 25).get_page(request.GET.get("page"))
    return render(
        request,
        "vacancies/vacancy_list.html",
        {"organization": organization, "page": page},
    )


@login_required
def vacancy_create(request, organization_slug: str):
    organization = _visible_organization(request, organization_slug)
    selected_client = _requested_active_client(request, organization)
    form = VacancyCreateForm(
        request.POST or None,
        request.FILES or None,
        organization=organization,
        initial={"client_company": selected_client} if selected_client else None,
    )
    if request.method == "POST" and form.is_valid():
        vacancy = create_vacancy_with_requirements(
            organization=organization,
            user=request.user,
            vacancy_values=vacancy_values_from_form(form),
            source_provenance=vacancy_source_provenance_from_form(form),
        )
        requirements = vacancy.requirement_versions.get(version=1)
        try:
            result = extract_vacancy_requirements(
                requirements=requirements,
                user=request.user,
            )
        except (AIGatewayError, ValidationError) as error:
            public_message = (
                "; ".join(error.messages)
                if isinstance(error, ValidationError)
                else str(error)
            )
            messages.error(
                request,
                "AI analysis could not finish, but the vacancy was saved. "
                f"{public_message} Review and complete the matching details manually.",
            )
            return redirect(
                "vacancies:requirements-review",
                organization_slug=organization.slug,
                vacancy_id=vacancy.pk,
                requirements_id=requirements.pk,
            )
        requirements = result.requirements
        messages.success(
            request,
            "Vacancy analyzed. Check the essentials and anything AI could not "
            "determine.",
        )
        return redirect(
            "vacancies:requirements-review",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
            requirements_id=requirements.pk,
        )

    return render(
        request,
        "vacancies/vacancy_form.html",
        {
            "organization": organization,
            "form": form,
            "heading": "Add vacancy",
            "lede": (
                "Paste a vacancy or upload its file. AI prepares the matching "
                "details for a quick review."
            ),
            "submit_label": "Analyze vacancy with AI",
            "cancel_url": reverse("vacancies:vacancy-list", args=[organization.slug]),
            "can_add_client_company": can_administer_organization(
                request.user, organization
            ),
            "add_client_url": _add_client_url(request, organization),
        },
    )


@login_required
def vacancy_edit(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    selected_client = _requested_active_client(request, organization)
    initial = None
    if selected_client is not None:
        initial = {"title": vacancy.title, "client_company": selected_client}
    form = VacancyEditForm(
        request.POST or None,
        organization=organization,
        vacancy=vacancy,
        initial=initial,
    )
    if request.method == "POST" and form.is_valid():
        try:
            vacancy = update_vacancy_details(
                vacancy=vacancy,
                user=request.user,
                values=vacancy_edit_values_from_form(form),
            )
        except ValidationError as error:
            form.add_error(None, "; ".join(error.messages))
        else:
            messages.success(request, "Vacancy details updated.")
            return redirect("vacancies:vacancy-detail", organization.slug, vacancy.pk)
    return render(
        request,
        "vacancies/vacancy_form.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "form": form,
            "heading": "Edit vacancy",
            "lede": (
                "Update the display title or optional hiring customer. The original "
                "job-description source and confirmed requirements stay unchanged."
            ),
            "submit_label": "Save vacancy",
            "cancel_url": reverse(
                "vacancies:vacancy-detail", args=[organization.slug, vacancy.pk]
            ),
            "can_add_client_company": can_administer_organization(
                request.user, organization
            ),
            "add_client_url": _add_client_url(request, organization),
        },
    )


@login_required
def vacancy_detail(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    versions = vacancy.requirement_versions.select_related("created_by", "confirmed_by")
    draft = versions.filter(status=VacancyRequirements.Status.DRAFT).first()
    current_requirements = vacancy.current_requirements
    latest_match_run = (
        MatchRun.objects.for_organization(organization)
        .filter(requirements__vacancy=vacancy)
        .first()
    )
    latest_match_run_staleness = (
        assess_match_run_staleness(run=latest_match_run, user=request.user)
        if latest_match_run is not None
        else None
    )
    latest_match_entries = []
    if latest_match_run is not None:
        latest_match_entries = list(
            latest_match_run.entries.select_related("candidate")
            .prefetch_related(
                "candidate__profile_versions", "assessments", "review_decisions"
            )
            .order_by("rank", "id")
        )
        for entry in latest_match_entries:
            entry.confirmed_profile = next(
                (
                    profile
                    for profile in entry.candidate.profile_versions.all()
                    if profile.status == "confirmed"
                ),
                None,
            )
            entry.latest_assessment = next(iter(entry.assessments.all()), None)
            latest_decision = next(iter(entry.review_decisions.all()), None)
            entry.current_review_decision = (
                latest_decision
                if latest_decision
                and entry.latest_assessment
                and latest_decision.assessment_id == entry.latest_assessment.pk
                else None
            )
    candidate_attention = []
    if current_requirements is not None:
        filter_report = filter_candidates(
            requirements=current_requirements,
            user=request.user,
        )
        for result in filter_report.results:
            latest_profile = next(iter(result.candidate.profile_versions.all()), None)
            if result.confirmed_profile is None:
                candidate_attention.append(
                    {
                        "result": result,
                        "status": "Profile not confirmed",
                        "reason": "Confirm the extracted profile before matching.",
                        "latest_profile": latest_profile,
                    }
                )
            elif result.outcome == FilterOutcome.REVIEW:
                candidate_attention.append(
                    {
                        "result": result,
                        "status": "Eligibility needs review",
                        "reason": "One or more eligibility facts are not recorded.",
                        "latest_profile": latest_profile,
                    }
                )
            elif result.outcome == FilterOutcome.FAILED:
                candidate_attention.append(
                    {
                        "result": result,
                        "status": "Not eligible",
                        "reason": "A confirmed fact fails an eligibility rule.",
                        "latest_profile": latest_profile,
                    }
                )
    attention_candidate_ids = {
        item["result"].candidate.pk for item in candidate_attention
    }
    decision_states = vacancy_decision_states(vacancy=vacancy)
    review_groups = {"pending": [], "approved": [], "revisit": [], "rejected": []}
    seen_candidates = set()
    for entry in latest_match_entries:
        if entry.candidate_id in attention_candidate_ids:
            seen_candidates.add(entry.candidate_id)
            continue
        entry.is_current_shortlist_entry = True
        seen_candidates.add(entry.candidate_id)
        state = decision_states.get(entry.candidate_id)
        entry.previous_review_decision = state.decision if state else None
        entry.changed_since_decision = bool(state and state.changed)
        if state and not state.changed:
            entry.current_review_decision = state.decision
            entry.latest_assessment = state.decision.assessment
            review_groups[state.decision.decision].append(entry)
        else:
            review_groups["pending"].append(entry)
    # A decided candidate remains visible even after falling outside the top-N
    # shortlist. The old rank is not presented as a current ranking.
    for candidate_id, state in decision_states.items():
        if candidate_id in seen_candidates or candidate_id in attention_candidate_ids:
            continue
        entry = state.decision.shortlist_entry
        entry.is_current_shortlist_entry = False
        entry.previous_review_decision = state.decision
        entry.changed_since_decision = state.changed
        entry.current_review_decision = None if state.changed else state.decision
        entry.latest_assessment = state.decision.assessment
        review_groups["pending" if state.changed else state.decision.decision].append(
            entry
        )
    for item in candidate_attention:
        state = decision_states.get(item["result"].candidate.pk)
        item["previous_review_decision"] = state.decision if state else None
    review_scope = request.GET.get("candidates", "pending")
    if review_scope not in review_groups:
        review_scope = "pending"
    candidate_review_tabs = [
        {"key": key, "label": label, "count": len(review_groups[key])}
        for key, label in [
            ("pending", "To review"),
            ("approved", "Approved"),
            ("revisit", "Revisit later"),
            ("rejected", "Rejected"),
        ]
    ]
    assessment_job = None
    assessment_processing = False
    assessment_finished = 0
    assessment_total = 0
    assessment_exceptions = 0
    if latest_match_run is not None:
        assessment_job = (
            BackgroundJob.objects.for_organization(organization)
            .filter(
                workflow=BackgroundJob.Workflow.SHORTLIST_ASSESSMENT_BATCH,
                scope_type=BackgroundJob.ScopeType.MATCH_RUN,
                scope_id=latest_match_run.pk,
            )
            .first()
        )
    if assessment_job is not None:
        tasks = list(assessment_job.tasks.all())
        assessment_total = len(tasks)
        active_states = {BackgroundTask.Status.QUEUED, BackgroundTask.Status.RUNNING}
        assessment_finished = sum(task.status not in active_states for task in tasks)
        assessment_exceptions = sum(
            task.status in {BackgroundTask.Status.FAILED, BackgroundTask.Status.SKIPPED}
            for task in tasks
        )
        assessment_processing = any(task.status in active_states for task in tasks)
        tasks_by_entry = {
            task.target_id: task
            for task in tasks
            if task.target_type == BackgroundTask.TargetType.SHORTLIST_ENTRY
        }
        for entry in latest_match_entries:
            task = tasks_by_entry.get(entry.pk)
            entry.assessment_task_status = task.status if task else ""
    historical_runs_query = MatchRun.objects.for_organization(organization).filter(
        requirements__vacancy=vacancy
    )
    if latest_match_run is not None:
        historical_runs_query = historical_runs_query.exclude(pk=latest_match_run.pk)
    historical_match_runs = list(historical_runs_query[:10])
    confirmed_hard_constraint_rules = (
        current_requirements.hard_constraint_rules.select_related("skill")
        if current_requirements is not None
        else ()
    )
    requirements_confirmed = bool(
        current_requirements is not None
        and request.GET.get("confirmed") == str(current_requirements.version)
    )
    confirmation_opened = bool(
        requirements_confirmed
        and request.GET.get("opened") == "1"
        and vacancy.status == Vacancy.Status.OPEN
    )
    vacancy_candidate_query = (
        Candidate.objects.for_vacancy(vacancy)
        .not_deleted()
        .prefetch_related("profile_versions", "documents")
        .order_by("full_name", "id")
    )
    vacancy_candidate_count = vacancy_candidate_query.count()
    vacancy_candidates = list(vacancy_candidate_query[:5])
    for candidate in vacancy_candidates:
        candidate.latest_profile = next(iter(candidate.profile_versions.all()), None)
    return render(
        request,
        "vacancies/vacancy_detail.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "current_requirements": current_requirements,
            "confirmed_hard_constraint_rules": confirmed_hard_constraint_rules,
            "latest_match_run": latest_match_run,
            "latest_match_run_staleness": latest_match_run_staleness,
            "latest_match_entries": latest_match_entries,
            "visible_review_entries": review_groups[review_scope],
            "candidate_review_tabs": candidate_review_tabs,
            "last_email_decision": None,
            "candidate_review_scope": review_scope,
            "has_vacancy_decisions": bool(decision_states),
            "pending_review_count": len(review_groups["pending"]),
            "assessment_job": assessment_job,
            "assessment_processing": assessment_processing,
            "assessment_finished": assessment_finished,
            "assessment_total": assessment_total,
            "assessment_exceptions": assessment_exceptions,
            "candidate_attention": candidate_attention,
            "historical_match_runs": historical_match_runs,
            "draft": draft,
            "versions": versions,
            "status_transitions": available_vacancy_status_transitions(vacancy),
            "requirements_confirmed": requirements_confirmed,
            "confirmation_opened": confirmation_opened,
            "vacancy_candidates": vacancy_candidates,
            "vacancy_candidate_count": vacancy_candidate_count,
            "can_administer": can_administer_organization(request.user, organization),
        },
    )


@login_required
@require_POST
def vacancy_status_change(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    try:
        vacancy = change_vacancy_status(
            vacancy=vacancy,
            user=request.user,
            new_status=request.POST.get("status", ""),
        )
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
    else:
        messages.success(
            request,
            f"Vacancy status changed to {vacancy.get_status_display()}.",
        )
    return redirect(
        "vacancies:vacancy-detail",
        organization_slug=organization.slug,
        vacancy_id=vacancy.pk,
    )


@login_required
def vacancy_delete(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    if request.method == "POST":
        delete_vacancy(vacancy=vacancy, user=request.user)
        messages.success(
            request,
            f'Deleted vacancy "{vacancy.title}" from the recruiter workspace.',
        )
        return redirect(
            "vacancies:vacancy-list",
            organization_slug=organization.slug,
        )

    return render(
        request,
        "vacancies/vacancy_confirm_delete.html",
        {"organization": organization, "vacancy": vacancy},
    )


@login_required
def requirements_edit(
    request,
    organization_slug: str,
    vacancy_id: int,
    requirements_id: int,
):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    requirements = _visible_requirements(organization, vacancy, requirements_id)
    if requirements.status != VacancyRequirements.Status.DRAFT:
        messages.error(
            request,
            "Confirmed requirements are read-only. Create a new draft to correct them.",
        )
        return redirect(
            "vacancies:vacancy-detail",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
        )

    form = VacancyRequirementsForm(
        request.POST or None,
        requirements=requirements,
    )
    intent = request.POST.get("intent", "")
    sync_eligibility_controls = request.POST.get("eligibility_controls_present") == "1"
    eligibility_form = HardConstraintRuleForm(
        request.POST if request.method == "POST" and intent == "add_rule" else None,
        prefix="eligibility",
        requirements=requirements,
    )
    if request.method == "POST" and intent == "add_rule" and form.is_valid():
        rule_created = False
        with transaction.atomic():
            try:
                update_requirements_draft(
                    requirements=requirements,
                    user=request.user,
                    values=requirements_values_from_form(form),
                    validate_rules=not sync_eligibility_controls,
                )
                requirements.refresh_from_db()
                if sync_eligibility_controls:
                    sync_structured_eligibility_rules(
                        requirements=requirements,
                        user=request.user,
                        selections=eligibility_values_from_form(form),
                    )
            except ValidationError as error:
                form.add_error(None, "; ".join(error.messages))
            else:
                eligibility_form = HardConstraintRuleForm(
                    request.POST,
                    prefix="eligibility",
                    requirements=requirements,
                )
                if eligibility_form.is_valid():
                    try:
                        create_hard_constraint_rule(
                            requirements=requirements,
                            user=request.user,
                            **hard_constraint_values_from_form(eligibility_form),
                        )
                    except ValidationError as error:
                        eligibility_form.add_error(None, "; ".join(error.messages))
                    else:
                        rule_created = True
                if not rule_created:
                    transaction.set_rollback(True)
        if rule_created:
            messages.success(
                request,
                "Saved the requirements draft and added the eligibility rule.",
            )
            return redirect(
                reverse(
                    "vacancies:requirements-edit",
                    args=[organization.slug, vacancy.pk, requirements.pk],
                )
                + "#eligibility-rules"
            )
    elif request.method == "POST" and form.is_valid():
        saved = False
        with transaction.atomic():
            try:
                update_requirements_draft(
                    requirements=requirements,
                    user=request.user,
                    values=requirements_values_from_form(form),
                    validate_rules=not sync_eligibility_controls,
                )
                requirements.refresh_from_db()
                if sync_eligibility_controls:
                    sync_structured_eligibility_rules(
                        requirements=requirements,
                        user=request.user,
                        selections=eligibility_values_from_form(form),
                    )
            except ValidationError as error:
                form.add_error(None, "; ".join(error.messages))
                transaction.set_rollback(True)
            else:
                saved = True
        if saved:
            messages.success(
                request,
                f"Saved requirements version {requirements.version}.",
            )
            if request.POST.get("intent") == "review":
                return redirect(
                    "vacancies:requirements-review",
                    organization_slug=organization.slug,
                    vacancy_id=vacancy.pk,
                    requirements_id=requirements.pk,
                )
            return redirect(
                "vacancies:requirements-edit",
                organization_slug=organization.slug,
                vacancy_id=vacancy.pk,
                requirements_id=requirements.pk,
            )

    return render(
        request,
        "vacancies/requirements_form.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "requirements": requirements,
            "form": form,
            "eligibility_form": eligibility_form,
            "hard_constraint_rules": requirements.hard_constraint_rules.select_related(
                "skill"
            ),
        },
    )


@login_required
def requirements_review(
    request,
    organization_slug: str,
    vacancy_id: int,
    requirements_id: int,
):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    requirements = _visible_requirements(organization, vacancy, requirements_id)
    if requirements.status != VacancyRequirements.Status.DRAFT:
        messages.info(request, "This requirements version is already confirmed.")
        return redirect(
            "vacancies:vacancy-detail",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
        )
    form = VacancyRequirementsReviewForm(
        request.POST or None,
        requirements=requirements,
    )
    vacancy_form_data = None
    if request.method == "POST":
        vacancy_form_data = request.POST.copy()
        vacancy_form_data.setdefault("title", vacancy.title)
        vacancy_form_data.setdefault("client_company", vacancy.client_company_id or "")
    vacancy_form = VacancyEditForm(
        vacancy_form_data,
        organization=organization,
        vacancy=vacancy,
    )
    intent = request.POST.get("intent", "")
    eligibility_form = HardConstraintRuleForm(
        request.POST if request.method == "POST" and intent == "add_rule" else None,
        prefix="eligibility",
        requirements=requirements,
    )
    if (
        request.method == "POST"
        and intent == "add_rule"
        and form.is_valid()
        and vacancy_form.is_valid()
    ):
        rule_created = False
        with transaction.atomic():
            try:
                update_requirements_draft(
                    requirements=requirements,
                    user=request.user,
                    values=review_requirements_values_from_form(
                        requirements=requirements,
                        form=form,
                    ),
                    validate_rules=False,
                )
                update_vacancy_details(
                    vacancy=vacancy,
                    user=request.user,
                    values=vacancy_edit_values_from_form(vacancy_form),
                )
                requirements.refresh_from_db()
                sync_structured_eligibility_rules(
                    requirements=requirements,
                    user=request.user,
                    selections=review_eligibility_values_from_form(
                        requirements=requirements,
                        form=form,
                    ),
                )
            except ValidationError as error:
                form.add_error(None, "; ".join(error.messages))
            else:
                eligibility_form = HardConstraintRuleForm(
                    request.POST,
                    prefix="eligibility",
                    requirements=requirements,
                )
                if eligibility_form.is_valid():
                    try:
                        create_hard_constraint_rule(
                            requirements=requirements,
                            user=request.user,
                            **hard_constraint_values_from_form(eligibility_form),
                        )
                    except ValidationError as error:
                        eligibility_form.add_error(None, "; ".join(error.messages))
                    else:
                        rule_created = True
                if not rule_created:
                    transaction.set_rollback(True)
        if rule_created:
            messages.success(
                request,
                "Saved the vacancy details and added the eligibility rule.",
            )
            return redirect(
                reverse(
                    "vacancies:requirements-review",
                    args=[organization.slug, vacancy.pk, requirements.pk],
                )
                + "#eligibility-rules"
            )
    elif request.method == "POST" and form.is_valid() and vacancy_form.is_valid():
        was_open = vacancy.status == Vacancy.Status.OPEN
        try:
            with transaction.atomic():
                update_requirements_draft(
                    requirements=requirements,
                    user=request.user,
                    values=review_requirements_values_from_form(
                        requirements=requirements,
                        form=form,
                    ),
                    validate_rules=False,
                )
                update_vacancy_details(
                    vacancy=vacancy,
                    user=request.user,
                    values=vacancy_edit_values_from_form(vacancy_form),
                )
                requirements.refresh_from_db()
                sync_structured_eligibility_rules(
                    requirements=requirements,
                    user=request.user,
                    selections=review_eligibility_values_from_form(
                        requirements=requirements,
                        form=form,
                    ),
                )
                if intent in {"confirm_and_upload", "confirm_and_open"}:
                    requirements, vacancy = confirm_requirements_and_open_vacancy(
                        requirements=requirements,
                        user=request.user,
                    )
        except ValidationError as error:
            form.add_error(None, "; ".join(error.messages))
        else:
            refreshed_run = (
                refresh_vacancy_shortlist(vacancy=vacancy, user=request.user)
                if intent in {"confirm_and_upload", "confirm_and_open"}
                else None
            )
            shortlist_message = (
                " The vacancy shortlist was updated." if refreshed_run else ""
            )
            if intent == "confirm_and_upload":
                messages.success(
                    request,
                    f"Confirmed requirements version {requirements.version}"
                    + ("." if was_open else " and opened the vacancy.")
                    + shortlist_message,
                )
                return redirect(
                    "candidates:vacancy-candidate-intake-create",
                    organization_slug=organization.slug,
                    vacancy_id=vacancy.pk,
                )
            if intent == "confirm_and_open":
                messages.success(
                    request,
                    f"Confirmed requirements version {requirements.version}"
                    + ("." if was_open else " and opened the vacancy.")
                    + shortlist_message,
                )
                detail_url = reverse(
                    "vacancies:vacancy-detail",
                    args=[organization.slug, vacancy.pk],
                )
                query = urlencode({"confirmed": requirements.version, "opened": "1"})
                return redirect(f"{detail_url}?{query}#requirements-confirmed")
            messages.success(request, "Matching essentials and eligibility saved.")
            return redirect(
                "vacancies:requirements-review",
                organization_slug=organization.slug,
                vacancy_id=vacancy.pk,
                requirements_id=requirements.pk,
            )
    return render(
        request,
        "vacancies/requirements_review.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "requirements": requirements,
            "form": form,
            "vacancy_form": vacancy_form,
            "eligibility_form": eligibility_form,
            "show_role_classification": (
                requirements.role_family not in {"unknown", "other"}
                or requirements.seniority != "unknown"
            ),
            "advanced_has_errors": any(
                form[field_name].errors
                for field_name in (
                    "language_requirements",
                    "education_requirements",
                    "certification_requirements",
                    "hard_constraints",
                    "ambiguities",
                    "eligibility_languages",
                    "eligibility_education",
                    "eligibility_certifications",
                )
            ),
            "hard_constraint_rules": requirements.hard_constraint_rules.select_related(
                "skill"
            ),
        },
    )


@login_required
@require_POST
def requirements_extract(
    request,
    organization_slug: str,
    vacancy_id: int,
    requirements_id: int,
):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    requirements = _visible_requirements(organization, vacancy, requirements_id)
    try:
        result = extract_vacancy_requirements(
            requirements=requirements,
            user=request.user,
        )
    except (AIGatewayError, ValidationError) as error:
        public_message = (
            "; ".join(error.messages)
            if isinstance(error, ValidationError)
            else str(error)
        )
        messages.error(request, public_message)
    else:
        messages.success(
            request,
            "AI suggestions were saved to the draft. Review the matching details "
            "before saving the vacancy.",
        )
        requirements = result.requirements
    return redirect(
        "vacancies:requirements-review",
        organization_slug=organization.slug,
        vacancy_id=vacancy.pk,
        requirements_id=requirements.pk,
    )


@login_required
@require_POST
def requirements_confirm(
    request,
    organization_slug: str,
    vacancy_id: int,
    requirements_id: int,
):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    requirements = _visible_requirements(organization, vacancy, requirements_id)
    intent = request.POST.get("intent")
    open_vacancy = intent in {"confirm_and_open", "confirm_and_upload"}
    upload_candidates = intent == "confirm_and_upload"
    was_open = vacancy.status == Vacancy.Status.OPEN
    try:
        if open_vacancy:
            requirements, vacancy = confirm_requirements_and_open_vacancy(
                requirements=requirements,
                user=request.user,
            )
        else:
            requirements = confirm_requirements_draft(
                requirements=requirements,
                user=request.user,
            )
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
        return redirect(
            "vacancies:requirements-review",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
            requirements_id=requirements.pk,
        )
    else:
        action = " and opened the vacancy" if open_vacancy and not was_open else ""
        refreshed_run = refresh_vacancy_shortlist(
            vacancy=vacancy,
            user=request.user,
        )
        messages.success(
            request,
            f"Confirmed requirements version {requirements.version}{action}."
            + (" The vacancy shortlist was updated." if refreshed_run else ""),
        )
    if upload_candidates:
        return redirect(
            "candidates:vacancy-candidate-intake-create",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
        )
    detail_url = reverse(
        "vacancies:vacancy-detail",
        args=[organization.slug, vacancy.pk],
    )
    query = urlencode(
        {
            "confirmed": requirements.version,
            "opened": "1" if open_vacancy else "0",
        }
    )
    return redirect(f"{detail_url}?{query}#requirements-confirmed")


@login_required
@require_POST
def requirements_new_draft(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = _visible_vacancy(organization, vacancy_id)
    requirements, created = create_next_requirements_draft(
        vacancy=vacancy,
        user=request.user,
    )
    if created:
        messages.success(
            request,
            f"Created editable requirements version {requirements.version}.",
        )
    else:
        messages.info(request, "Opened the existing requirements draft.")
    return redirect(
        "vacancies:requirements-review",
        organization_slug=organization.slug,
        vacancy_id=vacancy.pk,
        requirements_id=requirements.pk,
    )
