from collections import Counter

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from candidates.models import CandidateDocument, CandidateIntakeItem, CandidateProfile
from matching.models import MatchAssessment, MatchRun, ReviewDecision, ShortlistEntry
from operations.models import BackgroundJob, BackgroundTask
from operations.profile_failures import profile_evidence_failure_label
from operations.services import (
    queue_candidate_profile_batch,
    queue_shortlist_assessment_batch,
    retry_background_job,
)
from organizations.models import Organization
from organizations.permissions import has_organization_access
from vacancies.models import Vacancy

FAILURE_LABELS = {
    "ai_request_failed": "AI request could not be completed",
    "ai_configuration_error": "AI service is not configured",
    "ai_service_unavailable": "AI service is temporarily unavailable",
    "ai_invalid_response": "AI response did not pass validation",
    "authorization_failed": "Recruiter access is no longer active",
    "target_authorization_failed": (
        "Access to the processing target could not be verified"
    ),
    "application_validation": "Inputs changed or did not pass safety validation",
    "confirmed_profile_required": "Confirmed candidate profile required",
    "target_unavailable": "Target record is no longer available",
    "unexpected_processing_error": "Unexpected processing failure",
}


def _organization(request, slug: str) -> Organization:
    return get_object_or_404(
        Organization.objects.visible_to(request.user),
        slug=slug,
    )


@login_required
@require_POST
def candidate_profile_batch_queue(request, organization_slug: str):
    organization = _organization(request, organization_slug)
    try:
        result = queue_candidate_profile_batch(
            organization=organization,
            user=request.user,
        )
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
        return redirect("candidates:candidate-list", organization.slug)
    messages.success(
        request,
        (
            "Profile extraction job queued. Drafts still require evidence review and "
            "individual confirmation."
            if result.created
            else "The same profile extraction job is already available."
        ),
    )
    return redirect("operations:job-detail", organization.slug, result.job.pk)


@login_required
@require_POST
def shortlist_assessment_batch_queue(
    request,
    organization_slug: str,
    vacancy_id: int,
    match_run_id: int,
):
    organization = _organization(request, organization_slug)
    vacancy = get_object_or_404(
        Vacancy.objects.for_organization(organization).active(),
        pk=vacancy_id,
    )
    run = get_object_or_404(
        MatchRun.objects.for_organization(organization),
        pk=match_run_id,
        requirements__vacancy=vacancy,
    )
    try:
        result = queue_shortlist_assessment_batch(run=run, user=request.user)
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
        return redirect(
            "vacancies:vacancy-detail",
            organization.slug,
            vacancy.pk,
        )
    messages.success(
        request,
        (
            "Whole-shortlist assessment job queued. Final decisions remain individual."
            if result.created
            else "The assessment job for this shortlist is already available."
        ),
    )
    vacancy_url = reverse(
        "vacancies:vacancy-detail", args=[organization.slug, vacancy.pk]
    )
    return redirect(f"{vacancy_url}#shortlist-title")


@login_required
def job_list(request, organization_slug: str):
    organization = _organization(request, organization_slug)
    jobs = BackgroundJob.objects.for_organization(organization).select_related(
        "created_by"
    )
    page = Paginator(jobs, 25).get_page(request.GET.get("page"))
    return render(
        request,
        "operations/job_list.html",
        {"organization": organization, "page": page},
    )


def _present_task(task: BackgroundTask, organization: Organization) -> None:
    task.target_label = f"Target {task.target_id}"
    task.target_url = ""
    task.result_url = ""
    task.source_url = ""
    if task.target_type == BackgroundTask.TargetType.CANDIDATE_DOCUMENT:
        document = (
            CandidateDocument.objects.for_organization(organization)
            .select_related("candidate")
            .filter(pk=task.target_id)
            .first()
        )
        if document is not None:
            task.source_url = reverse(
                "candidates:candidate-document-download",
                args=[organization.slug, document.candidate_id, document.pk],
            )
            task.target_label = document.candidate.full_name
            task.target_url = reverse(
                "candidates:candidate-detail",
                args=[organization.slug, document.candidate_id],
            )
    elif task.target_type == BackgroundTask.TargetType.REVIEW_DECISION:
        decision = (
            ReviewDecision.objects.for_organization(organization)
            .select_related("shortlist_entry__candidate")
            .filter(pk=task.target_id)
            .first()
        )
        if decision:
            task.target_label = decision.shortlist_entry.candidate.full_name
            task.target_url = reverse(
                "matching:assessment-review-detail",
                args=[organization.slug, decision.assessment_id],
            )
    else:
        entry = (
            ShortlistEntry.objects.for_organization(organization)
            .select_related("candidate")
            .filter(pk=task.target_id)
            .first()
        )
        if entry is not None:
            task.target_label = entry.candidate.full_name
            task.target_url = reverse(
                "candidates:candidate-detail",
                args=[organization.slug, entry.candidate_id],
            )
    if task.result_type == BackgroundTask.ResultType.CANDIDATE_PROFILE:
        profile = (
            CandidateProfile.objects.for_organization(organization)
            .filter(pk=task.result_id)
            .first()
        )
        if profile is not None:
            task.result_url = reverse(
                "candidates:candidate-profile-detail",
                args=[organization.slug, profile.candidate_id, profile.pk],
            )
    elif task.result_type == BackgroundTask.ResultType.MATCH_ASSESSMENT:
        assessment = (
            MatchAssessment.objects.for_organization(organization)
            .filter(pk=task.result_id)
            .first()
        )
        if assessment is not None:
            task.result_url = reverse(
                "matching:assessment-review-detail",
                args=[organization.slug, assessment.pk],
            )
    if task.result_type == BackgroundTask.ResultType.OUTREACH_DRAFT:
        from outreach.models import OutreachDraft

        draft = (
            OutreachDraft.objects.for_organization(organization)
            .filter(pk=task.result_id)
            .first()
        )
        if draft:
            task.result_url = reverse(
                "outreach:outreach-draft-detail", args=[organization.slug, draft.pk]
            )
    task.failure_label = profile_evidence_failure_label(
        task.failure_code
    ) or FAILURE_LABELS.get(
        task.failure_code,
        "Processing exception requires review",
    )
    if (
        task.failure_code in {"authorization_failed", "target_authorization_failed"}
        and task.job.workflow == BackgroundJob.Workflow.VACANCY_EMAIL_BATCH
        and has_organization_access(task.job.created_by, organization)
    ):
        task.failure_label = (
            "Email task access check failed; recruiter access is currently active. "
            "Stop and restart the updated background worker, then retry this task."
        )


def _origin_intake_for_job(
    *, job: BackgroundJob, tasks: list[BackgroundTask], organization: Organization
):
    if job.workflow != BackgroundJob.Workflow.CANDIDATE_PROFILE_BATCH:
        return None
    document_ids = {
        task.target_id
        for task in tasks
        if task.target_type == BackgroundTask.TargetType.CANDIDATE_DOCUMENT
    }
    if not document_ids:
        return None
    intake_items = list(
        CandidateIntakeItem.objects.for_organization(organization)
        .filter(
            status=CandidateIntakeItem.Status.CREATED,
            accepted_document_id__in=document_ids,
        )
        .select_related("batch")
    )
    if {item.accepted_document_id for item in intake_items} != document_ids:
        return None
    batches = {item.batch_id: item.batch for item in intake_items}
    return next(iter(batches.values())) if len(batches) == 1 else None


def _format_elapsed(started_at, ended_at) -> str:
    total_seconds = max(0, round((ended_at - started_at).total_seconds()))
    if total_seconds < 1:
        return "< 1 sec"
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours} hr {minutes} min"
    if minutes:
        return f"{minutes} min {seconds} sec"
    return f"{seconds} sec"


@login_required
def job_detail(request, organization_slug: str, job_id: int):
    organization = _organization(request, organization_slug)
    job = get_object_or_404(
        BackgroundJob.objects.for_organization(organization).select_related(
            "created_by"
        ),
        pk=job_id,
    )
    tasks = list(job.tasks.all())
    for task in tasks:
        _present_task(task, organization)
    task_counts = Counter(task.status for task in tasks)
    job.queued_count = task_counts[BackgroundTask.Status.QUEUED]
    job.running_count = task_counts[BackgroundTask.Status.RUNNING]
    job.finished_count = len(tasks) - job.queued_count - job.running_count
    assessment_run = None
    if (
        job.workflow == BackgroundJob.Workflow.SHORTLIST_ASSESSMENT_BATCH
        and job.scope_type == BackgroundJob.ScopeType.MATCH_RUN
    ):
        assessment_run = (
            MatchRun.objects.for_organization(organization)
            .select_related("requirements__vacancy")
            .filter(pk=job.scope_id, requirements__vacancy__deleted_at__isnull=True)
            .first()
        )
    job.last_updated_at = max(
        [job.updated_at, *(task.updated_at for task in tasks)],
    )
    job.elapsed_label = "Duration" if job.completed_at else "Elapsed"
    job.elapsed_display = (
        _format_elapsed(job.started_at, job.completed_at or timezone.now())
        if job.started_at
        else ""
    )
    return render(
        request,
        "operations/job_detail.html",
        {
            "organization": organization,
            "email_vacancy": (
                Vacancy.objects.for_organization(organization)
                .active()
                .filter(pk=job.scope_id)
                .first()
                if job.workflow == BackgroundJob.Workflow.VACANCY_EMAIL_BATCH
                and job.scope_type == BackgroundJob.ScopeType.VACANCY
                else None
            ),
            "job": job,
            "tasks": tasks,
            "assessment_vacancy": assessment_run.requirements.vacancy
            if assessment_run
            else None,
            "job_is_processing": bool(tasks)
            and bool(
                job.queued_count
                or job.running_count
                or job.status
                in {BackgroundJob.Status.QUEUED, BackgroundJob.Status.RUNNING}
            ),
            "origin_intake": _origin_intake_for_job(
                job=job,
                tasks=tasks,
                organization=organization,
            ),
        },
    )


@login_required
@require_POST
def job_retry(request, organization_slug: str, job_id: int, task_id: int | None = None):
    organization = _organization(request, organization_slug)
    job = get_object_or_404(
        BackgroundJob.objects.for_organization(organization),
        pk=job_id,
    )
    if task_id is not None:
        get_object_or_404(job.tasks.all(), pk=task_id)
    count = retry_background_job(job=job, user=request.user, task_id=task_id)
    if count:
        messages.success(request, f"Requeued {count} exception target(s).")
    else:
        messages.error(request, "This job has no failed or skipped targets to retry.")
    tasks = list(job.tasks.all())
    origin_intake = _origin_intake_for_job(
        job=job,
        tasks=tasks,
        organization=organization,
    )
    if origin_intake is not None:
        return redirect(
            "candidates:candidate-intake-detail",
            organization.slug,
            origin_intake.pk,
        )
    return redirect("operations:job-detail", organization.slug, job.pk)
