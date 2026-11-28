import hashlib
from dataclasses import dataclass

from django.core.exceptions import ValidationError
from django.db import transaction

from accounts.models import User
from candidates.ai_extraction import confirm_candidate_profile
from candidates.classification_notes import review_ambiguities
from candidates.models import (
    Candidate,
    CandidateIntakeBatch,
    CandidateIntakeItem,
    CandidateProfile,
)
from candidates.profile_review import candidate_profile_conflicts
from operations.models import BackgroundJob, BackgroundTask
from operations.profile_failures import profile_evidence_failure_label
from organizations.permissions import require_organization_object_access

PROFILE_PROCESSING = "processing"
PROFILE_READY = "ready"
PROFILE_NEEDS_REVIEW = "needs_review"
PROFILE_CONFIRMED = "confirmed"


@dataclass(frozen=True)
class IntakeProfileReviewRow:
    item: CandidateIntakeItem
    profile: CandidateProfile | None
    status: str
    reason: str
    task: BackgroundTask | None = None

    @property
    def retryable(self) -> bool:
        return (
            self.profile is None
            and self.task is not None
            and self.task.status
            in {BackgroundTask.Status.SKIPPED, BackgroundTask.Status.FAILED}
        )

    @property
    def processing_label(self) -> str:
        if self.task and self.task.status == BackgroundTask.Status.QUEUED:
            return "Queued - waiting for worker"
        return "Extracting and checking CV facts"

    @property
    def eligible(self) -> bool:
        return self.status == PROFILE_READY

    @property
    def skill_count(self) -> int:
        return len(self.profile.skills) if self.profile else 0

    @property
    def fact_count(self) -> int:
        """Count saved non-skill facts, excluding unknowns and evidence copies."""
        if self.profile is None:
            return 0
        profile = self.profile
        scalar_count = sum(
            bool(value.strip())
            for value in (
                profile.relevant_experience_summary,
                profile.location,
                profile.availability,
            )
        )
        return (
            scalar_count
            + (profile.work_mode_preference != CandidateProfile.WorkMode.UNKNOWN)
            + sum(
                len(values)
                for values in (
                    profile.employment_history,
                    profile.languages,
                    profile.education,
                    profile.certifications,
                    profile.employment_type_preferences,
                )
            )
        )

    @property
    def conflict_count(self) -> int:
        if self.profile is None or self.item.candidate is None:
            return 0
        return len(
            candidate_profile_conflicts(
                candidate=self.item.candidate, profile=self.profile
            )
        )

    @property
    def status_label(self) -> str:
        return {
            PROFILE_PROCESSING: self.processing_label,
            PROFILE_READY: "Ready to confirm",
            PROFILE_NEEDS_REVIEW: "Needs individual review",
            PROFILE_CONFIRMED: "Already confirmed",
        }[self.status]


@dataclass(frozen=True)
class IntakeProfileReview:
    rows: tuple[IntakeProfileReviewRow, ...]

    @property
    def queued_count(self) -> int:
        return sum(bool(row.task and row.task.status == "queued") for row in self.rows)

    @property
    def running_count(self) -> int:
        return sum(bool(row.task and row.task.status == "running") for row in self.rows)

    @property
    def completed_count(self) -> int:
        return sum(
            bool(row.task and row.task.status in {"succeeded", "failed", "skipped"})
            for row in self.rows
        )

    @property
    def eligible_rows(self) -> tuple[IntakeProfileReviewRow, ...]:
        return tuple(row for row in self.rows if row.eligible)

    @property
    def excluded_rows(self) -> tuple[IntakeProfileReviewRow, ...]:
        return self.needs_review_rows

    @property
    def processing_rows(self) -> tuple[IntakeProfileReviewRow, ...]:
        return tuple(row for row in self.rows if row.status == PROFILE_PROCESSING)

    @property
    def needs_review_rows(self) -> tuple[IntakeProfileReviewRow, ...]:
        return tuple(row for row in self.rows if row.status == PROFILE_NEEDS_REVIEW)

    @property
    def confirmed_rows(self) -> tuple[IntakeProfileReviewRow, ...]:
        return tuple(row for row in self.rows if row.status == PROFILE_CONFIRMED)


def _source_text_sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def review_intake_profiles(
    *, batch: CandidateIntakeBatch, user: User
) -> IntakeProfileReview:
    require_organization_object_access(user, batch)
    items = tuple(
        CandidateIntakeItem.objects.for_organization(batch.organization)
        .filter(batch=batch, status=CandidateIntakeItem.Status.CREATED)
        .select_related("candidate", "accepted_document")
        .prefetch_related("accepted_document__profile_versions")
        .order_by("id")
    )
    document_ids = [
        item.accepted_document_id for item in items if item.accepted_document_id
    ]
    latest_task_by_document: dict[int, BackgroundTask] = {}
    for task in (
        BackgroundTask.objects.filter(
            job__organization=batch.organization,
            job__workflow=BackgroundJob.Workflow.CANDIDATE_PROFILE_BATCH,
            target_type=BackgroundTask.TargetType.CANDIDATE_DOCUMENT,
            target_id__in=document_ids,
        )
        .select_related("job")
        .order_by("id")
    ):
        latest_task_by_document[task.target_id] = task

    rows: list[IntakeProfileReviewRow] = []
    for item in items:
        candidate = item.candidate
        document = item.accepted_document
        if candidate is None or document is None:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=None,
                    status=PROFILE_NEEDS_REVIEW,
                    reason="No exact accepted CV is linked to this intake record.",
                )
            )
            continue
        profiles = list(document.profile_versions.all())
        latest = max(profiles, key=lambda profile: profile.version, default=None)
        if latest is None:
            task = latest_task_by_document.get(document.pk)
            if task and task.status in {
                BackgroundTask.Status.QUEUED,
                BackgroundTask.Status.RUNNING,
            }:
                reason = (
                    "Profile creation is queued and waiting for the background worker."
                    if task.status == BackgroundTask.Status.QUEUED
                    else "The background worker is creating this profile draft."
                )
                status = PROFILE_PROCESSING
            elif task and task.status in {
                BackgroundTask.Status.SKIPPED,
                BackgroundTask.Status.FAILED,
            }:
                reason = profile_evidence_failure_label(task.failure_code) or (
                    "Profile creation needs attention. Review the background job "
                    "before trying again."
                )
                status = PROFILE_NEEDS_REVIEW
            else:
                reason = (
                    "No profile draft exists yet. Queue profile creation for this CV."
                )
                status = PROFILE_NEEDS_REVIEW
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=None,
                    status=status,
                    reason=reason,
                )
            )
            continue
        if latest.status == CandidateProfile.Status.CONFIRMED:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_CONFIRMED,
                    reason="This exact profile is already confirmed.",
                )
            )
            continue
        if candidate.status != Candidate.Status.ACTIVE:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_NEEDS_REVIEW,
                    reason="The candidate is not active.",
                )
            )
            continue
        if review_ambiguities(latest):
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_NEEDS_REVIEW,
                    reason=(
                        "Profile saved. Review the extracted information "
                        "before confirming."
                    ),
                )
            )
            continue
        if latest.excluded_sensitive_content_detected:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_NEEDS_REVIEW,
                    reason=(
                        "Sensitive-prefixed source content was removed; review this "
                        "profile individually."
                    ),
                )
            )
            continue
        conflicts = candidate_profile_conflicts(candidate=candidate, profile=latest)
        if conflicts:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_NEEDS_REVIEW,
                    reason=" ".join(conflict.message for conflict in conflicts),
                )
            )
            continue
        if (
            document.deleted_at is not None
            or document.sha256 != latest.source_document_sha256
            or _source_text_sha256(document.extracted_text) != latest.source_text_sha256
        ):
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_NEEDS_REVIEW,
                    reason="The source CV changed after extraction.",
                )
            )
            continue
        newer_confirmed = candidate.profile_versions.filter(
            status=CandidateProfile.Status.CONFIRMED,
            version__gt=latest.version,
        ).exists()
        if newer_confirmed:
            rows.append(
                IntakeProfileReviewRow(
                    item=item,
                    task=latest_task_by_document.get(item.accepted_document_id),
                    profile=latest,
                    status=PROFILE_CONFIRMED,
                    reason="A newer candidate profile is already confirmed.",
                )
            )
            continue
        rows.append(
            IntakeProfileReviewRow(
                item=item,
                task=latest_task_by_document.get(item.accepted_document_id),
                profile=latest,
                status=PROFILE_READY,
                reason="Evidence validated with no recorded review exception.",
            )
        )
    return IntakeProfileReview(rows=tuple(rows))


@transaction.atomic
def confirm_all_eligible_intake_profiles(
    *, batch: CandidateIntakeBatch, user: User
) -> tuple[CandidateProfile, ...]:
    require_organization_object_access(user, batch)
    CandidateIntakeBatch.objects.select_for_update().get(pk=batch.pk)
    review = review_intake_profiles(batch=batch, user=user)
    eligible = review.eligible_rows
    if not eligible:
        raise ValidationError("No profile drafts are ready for confirmation.")

    confirmed: list[CandidateProfile] = []
    for row in eligible:
        confirmed.append(confirm_candidate_profile(profile=row.profile, user=user))
    return tuple(confirmed)
