"""Vacancy-scoped email preparation; never approval or delivery."""

from django.core.exceptions import ValidationError
from django.db import transaction

from matching.vacancy_reviews import vacancy_decision_states
from operations.models import BackgroundJob, BackgroundTask
from organizations.models import Organization
from organizations.permissions import require_organization_object_access
from outreach.generation import (
    assess_outreach_draft_eligibility,
    generate_outreach_draft,
)
from outreach.models import GmailDelivery, OutreachDraft
from outreach.workflow import assess_contact_permission


def vacancy_email_rows(*, vacancy, user, include_history=False):
    require_organization_object_access(user, vacancy)
    states = vacancy_decision_states(vacancy=vacancy)
    decision_ids = [state.decision.pk for state in states.values()]
    deliveries = {
        item.decision_id: item
        for item in GmailDelivery.objects.filter(decision_id__in=decision_ids)
        .prefetch_related("resolutions")
        .order_by("attempt", "pk")
    }
    drafts = {}
    for draft in (
        OutreachDraft.objects.for_organization(vacancy.organization)
        .filter(review_decision_id__in=decision_ids)
        .select_related("final_approval")
        .prefetch_related("manual_actions")
        .order_by("-created_at", "-id")
    ):
        drafts.setdefault(draft.review_decision_id, draft)
    tasks = {}
    for task in BackgroundTask.objects.filter(
        job__organization=vacancy.organization,
        job__workflow=BackgroundJob.Workflow.VACANCY_EMAIL_BATCH,
        job__scope_type=BackgroundJob.ScopeType.VACANCY,
        job__scope_id=vacancy.pk,
        target_type=BackgroundTask.TargetType.REVIEW_DECISION,
        target_id__in=decision_ids,
    ).order_by("-created_at", "-id"):
        tasks.setdefault(task.target_id, task)
    previous_drafts = {}
    for draft in (
        OutreachDraft.objects.for_organization(vacancy.organization)
        .filter(shortlist_entry__match_run__requirements__vacancy=vacancy)
        .select_related("shortlist_entry")
        .order_by("-created_at", "-id")
    ):
        previous_drafts.setdefault(draft.shortlist_entry.candidate_id, draft)
    rows = []
    for state in states.values():
        decision = state.decision
        candidate = decision.shortlist_entry.candidate
        draft = drafts.get(decision.pk)
        task = tasks.get(decision.pk)
        active = bool(task and task.status in {"queued", "running"})
        contact = assess_contact_permission(candidate=candidate, vacancy=vacancy)
        eligibility = assess_outreach_draft_eligibility(decision=decision, user=user)
        historical = state.changed or not eligibility.can_generate
        reason = ""
        if historical:
            reason = (
                "Review changed candidate or vacancy information "
                "before preparing email."
            )
        elif not candidate.email.strip():
            reason = "Add the candidate's email address."
        elif not contact.can_proceed:
            reason = contact.reason
        if historical:
            status = "Historical · decision no longer current"
        elif reason:
            status = "Blocked"
        elif active:
            status = "Preparing"
        elif draft:
            status = (
                "Ready for email app"
                if getattr(draft, "final_approval", None)
                else "Draft"
            )
            if list(draft.manual_actions.all()):
                status = "Used externally · delivery unconfirmed"
        elif task and task.status in {"failed", "skipped"}:
            status = "Preparation needs attention"
        else:
            status = "Not prepared"
        gmail_delivery = deliveries.get(decision.pk)
        if gmail_delivery and not historical and not reason:
            status = gmail_delivery.status_label
        rows.append(
            {
                "historical": historical,
                "gmail_delivery": gmail_delivery,
                "previous_draft": (
                    previous_drafts.get(candidate.pk) if not draft else None
                ),
                "candidate": candidate,
                "decision": decision,
                "draft": draft,
                "status": status,
                "blocked_reason": reason,
                "can_prepare": not reason
                and not draft
                and not active
                and not (task and task.status in {"failed", "skipped"}),
                "processing": active,
                "task": task,
            }
        )
    return sorted(
        [row for row in rows if include_history or not row["historical"]],
        key=lambda row: (
            row["decision"].decision,
            row["candidate"].full_name,
            row["candidate"].pk,
        ),
    )


@transaction.atomic
def queue_vacancy_emails(
    *, vacancy, user, decision_ids, guidance="", follow_up_date=""
):
    from operations.services import _create_job, _idempotency_key

    require_organization_object_access(user, vacancy)
    Organization.objects.select_for_update().get(pk=vacancy.organization_id)
    rows = {
        row["decision"].pk: row
        for row in vacancy_email_rows(vacancy=vacancy, user=user)
    }
    ids = sorted(set(decision_ids))
    if not ids or len(ids) > 50 or any(pk not in rows for pk in ids):
        raise ValidationError("Select up to 50 current decisions from this vacancy.")
    # Reject the entire selection before creating any work; no partial hidden batch.
    if any(not rows[pk]["can_prepare"] for pk in ids):
        raise ValidationError(
            "Some selected candidates are blocked, already preparing, or already "
            "have a draft. Refresh the email list."
        )
    if len(guidance) > 1000:
        raise ValidationError("Keep candidate-facing details within 1,000 characters.")
    options = {"guidance": guidance, "follow_up_date": follow_up_date}
    return _create_job(
        organization=vacancy.organization,
        user=user,
        workflow=BackgroundJob.Workflow.VACANCY_EMAIL_BATCH,
        scope_type=BackgroundJob.ScopeType.VACANCY,
        scope_id=vacancy.pk,
        key=_idempotency_key(
            {
                "workflow": "vacancy_email_batch.v1",
                "vacancy": vacancy.pk,
                "decisions": ids,
                "previous_tasks": [
                    rows[pk]["task"].pk if rows[pk]["task"] else None for pk in ids
                ],
                "options": options,
            }
        ),
        targets=[(BackgroundTask.TargetType.REVIEW_DECISION, pk) for pk in ids],
        preparation_options=options,
    )


def process_email_preparation_task(task, gateway):
    from operations.services import _complete_task
    from vacancies.models import Vacancy

    if (
        task.job.scope_type != BackgroundJob.ScopeType.VACANCY
        or task.job.workflow != BackgroundJob.Workflow.VACANCY_EMAIL_BATCH
    ):
        raise ValidationError("Invalid email preparation scope.")
    vacancy = (
        Vacancy.objects.for_organization(task.job.organization)
        .active()
        .filter(pk=task.job.scope_id)
        .first()
    )
    if vacancy is None:
        raise ValidationError("Vacancy is unavailable.")
    rows = vacancy_email_rows(vacancy=vacancy, user=task.job.created_by)
    row = next((row for row in rows if row["decision"].pk == task.target_id), None)
    if row is None or row["blocked_reason"]:
        raise ValidationError("Current decision and contact permission are required.")
    existing = row["draft"]
    if existing:
        draft = existing
    else:
        options = task.job.preparation_options
        draft = generate_outreach_draft(
            decision=row["decision"],
            user=task.job.created_by,
            gateway=gateway,
            candidate_facing_guidance=options.get("guidance", ""),
            follow_up_date=options.get("follow_up_date", ""),
        ).draft
    _complete_task(
        task,
        status=BackgroundTask.Status.SUCCEEDED,
        result_type=BackgroundTask.ResultType.OUTREACH_DRAFT,
        result_id=draft.pk,
        outcome=BackgroundTask.Outcome.REUSED
        if existing
        else BackgroundTask.Outcome.CREATED,
    )
