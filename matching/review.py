from dataclasses import dataclass, replace

from django.core.exceptions import PermissionDenied
from django.db.models import OuterRef, Prefetch, Subquery

from accounts.models import User
from candidates.models import Candidate, CandidateProfile
from candidates.profile_review import candidate_profile_conflicts
from matching.models import MatchAssessment, ReviewDecision
from matching.staleness import MatchRunStaleness, assess_match_run_staleness
from organizations.models import Organization
from organizations.permissions import (
    require_organization_access,
    require_organization_object_access,
)
from vacancies.models import Vacancy


@dataclass(frozen=True)
class AssessmentReviewItem:
    """Compact, derived review state for one candidate/vacancy assessment."""

    assessment: MatchAssessment
    staleness: MatchRunStaleness
    current_profile_id: int | None
    gap_count: int
    uncertainty_count: int
    profile_ambiguity_count: int
    latest_decision: ReviewDecision | None
    decision_inputs_changed: bool | None = None
    profile_review_needed: bool = False

    @property
    def role_seniority_review_count(self) -> int:
        return sum(
            signal.get("status") == "unknown"
            for signal in self.assessment.shortlist_entry.discovery_signals
        )

    @property
    def profile_changed(self) -> bool:
        return self.current_profile_id != self.assessment.candidate_profile_id

    @property
    def inputs_changed(self) -> bool:
        if self.profile_review_needed:
            return True
        if self.decision_inputs_changed is not None:
            return self.decision_inputs_changed
        return self.staleness.is_stale or self.profile_changed

    @property
    def deterministic_review_needed(self) -> bool:
        return self.assessment.shortlist_entry.filter_outcome == "review"

    @property
    def current_decision(self) -> ReviewDecision | None:
        if (
            not self.inputs_changed
            and self.latest_decision is not None
            and self.latest_decision.assessment_id == self.assessment.pk
        ):
            return self.latest_decision
        return None

    @property
    def decision_pending(self) -> bool:
        return self.current_decision is None

    @property
    def needs_focus(self) -> bool:
        return any(
            (
                self.inputs_changed,
                self.gap_count,
                self.uncertainty_count,
                self.profile_ambiguity_count,
                self.deterministic_review_needed,
                self.role_seniority_review_count,
            )
        )

    @property
    def actionable_exception(self) -> bool:
        return self.inputs_changed or (self.decision_pending and self.needs_focus)

    @property
    def needs_attention(self) -> bool:
        return self.decision_pending or self.needs_focus

    @property
    def priority(self) -> tuple[int, int, int, int, float]:
        if self.inputs_changed:
            category = 0
        elif self.decision_pending:
            category = 1
        elif self.gap_count:
            category = 2
        elif self.uncertainty_count:
            category = 3
        elif (
            self.profile_ambiguity_count
            or self.deterministic_review_needed
            or self.role_seniority_review_count
        ):
            category = 4
        else:
            category = 5
        return (
            category,
            -self.gap_count,
            -self.uncertainty_count,
            -self.profile_ambiguity_count,
            -self.assessment.created_at.timestamp(),
        )


@dataclass(frozen=True)
class ProfileReviewException:
    """One latest draft profile that needs individual recruiter correction."""

    profile: CandidateProfile
    ambiguity_count: int
    conflict_count: int


@dataclass(frozen=True)
class AssessmentReviewQueue:
    items: tuple[AssessmentReviewItem, ...]
    total_count: int
    attention_count: int
    focus_count: int
    changed_count: int
    routine_count: int
    pending_count: int
    approved_count: int
    rejected_count: int
    revisit_count: int
    profile_exceptions: tuple[ProfileReviewException, ...]
    exception_count: int
    completed_count: int


def _profile_review_exceptions(
    organization: Organization,
    vacancy: Vacancy | None = None,
) -> tuple[ProfileReviewException, ...]:
    latest_profile_id = (
        CandidateProfile.objects.filter(candidate_id=OuterRef("candidate_id"))
        .order_by("-version", "-created_at", "-id")
        .values("pk")[:1]
    )
    profiles = (
        CandidateProfile.objects.for_organization(organization)
        .filter(
            pk=Subquery(latest_profile_id),
            status=CandidateProfile.Status.DRAFT,
            candidate__status=Candidate.Status.ACTIVE,
        )
        .select_related("candidate")
        .order_by("candidate__full_name", "candidate_id")
    )
    if vacancy is not None:
        profiles = profiles.filter(
            candidate__vacancy_considerations__vacancy=vacancy
        ).distinct()
    exceptions = []
    for profile in profiles:
        conflict_count = len(
            candidate_profile_conflicts(candidate=profile.candidate, profile=profile)
        )
        ambiguity_count = len(profile.ambiguities)
        if ambiguity_count or conflict_count:
            exceptions.append(
                ProfileReviewException(
                    profile=profile,
                    ambiguity_count=ambiguity_count,
                    conflict_count=conflict_count,
                )
            )
    return tuple(exceptions)


def _latest_assessments(organization: Organization):
    # Entry-local versions restart on each run; compare timestamps across runs.
    latest_assessment_id = (
        MatchAssessment.objects.filter(
            shortlist_entry__candidate_id=OuterRef("shortlist_entry__candidate_id"),
            requirements__vacancy_id=OuterRef("requirements__vacancy_id"),
            requirements__vacancy__organization=organization,
        )
        .order_by("-created_at", "-id")
        .values("pk")[:1]
    )
    current_profile_id = (
        CandidateProfile.objects.filter(
            candidate_id=OuterRef("shortlist_entry__candidate_id"),
            status=CandidateProfile.Status.CONFIRMED,
        )
        .order_by("-version", "-created_at", "-id")
        .values("pk")[:1]
    )
    return (
        MatchAssessment.objects.for_organization(organization)
        .filter(
            pk=Subquery(latest_assessment_id),
            shortlist_entry__match_run__requirements__vacancy__deleted_at__isnull=True,
        )
        .select_related(
            "candidate_profile",
            "created_by",
            "requirements",
            "shortlist_entry__candidate",
            "shortlist_entry__match_run__requirements__vacancy",
        )
        .prefetch_related(
            Prefetch(
                "shortlist_entry__review_decisions",
                queryset=ReviewDecision.objects.select_related(
                    "assessment", "created_by"
                ).order_by("-version", "-created_at", "-id"),
                to_attr="decision_history_for_review",
            )
        )
        .annotate(current_profile_id=Subquery(current_profile_id))
    )


def _review_item(
    assessment: MatchAssessment,
    *,
    staleness: MatchRunStaleness,
    latest_decision: ReviewDecision | None,
) -> AssessmentReviewItem:
    return AssessmentReviewItem(
        assessment=assessment,
        staleness=staleness,
        current_profile_id=assessment.current_profile_id,
        gap_count=len(assessment.gaps),
        uncertainty_count=len(assessment.uncertainties),
        profile_ambiguity_count=len(assessment.candidate_profile.ambiguities),
        latest_decision=latest_decision,
    )


def build_assessment_review_queue(
    *,
    organization: Organization,
    user: User,
    vacancy: Vacancy | None = None,
) -> AssessmentReviewQueue:
    """Return latest assessments with changed and exception-heavy items first."""
    require_organization_access(user, organization)
    if vacancy is not None:
        require_organization_object_access(user, vacancy)
        if vacancy.organization_id != organization.pk:
            raise PermissionDenied("Vacancy is outside this organization.")
    assessments = _latest_assessments(organization)
    if vacancy is not None:
        assessments = assessments.filter(requirements__vacancy=vacancy)
    from matching.vacancy_reviews import vacancy_decision_states

    decision_states_by_vacancy = {}
    staleness_by_run: dict[int, MatchRunStaleness] = {}
    items: list[AssessmentReviewItem] = []
    for assessment in assessments:
        run = assessment.shortlist_entry.match_run
        decision_history = assessment.shortlist_entry.decision_history_for_review
        latest_decision = decision_history[0] if decision_history else None
        if run.pk not in staleness_by_run:
            staleness_by_run[run.pk] = assess_match_run_staleness(run=run, user=user)
        review_vacancy = assessment.requirements.vacancy
        if review_vacancy.pk not in decision_states_by_vacancy:
            decision_states_by_vacancy[review_vacancy.pk] = vacancy_decision_states(
                vacancy=review_vacancy
            )
        state = decision_states_by_vacancy[review_vacancy.pk].get(
            assessment.shortlist_entry.candidate_id
        )
        if state and not state.changed:
            current_profile_id = assessment.current_profile_id
            assessment = state.decision.assessment
            assessment.current_profile_id = current_profile_id
            latest_decision = state.decision
        item = _review_item(
            assessment,
            staleness=staleness_by_run[run.pk],
            latest_decision=latest_decision,
        )
        if state and state.decision.assessment_id == assessment.pk:
            item = replace(item, decision_inputs_changed=state.changed)
        items.append(item)

    profile_exceptions = _profile_review_exceptions(organization, vacancy)
    profile_candidate_ids = {item.profile.candidate_id for item in profile_exceptions}
    items = [
        replace(item, profile_review_needed=True)
        if item.assessment.shortlist_entry.candidate_id in profile_candidate_ids
        else item
        for item in items
    ]
    items.sort(key=lambda item: item.priority)
    attention_count = sum(item.needs_attention for item in items)
    focus_count = sum(item.needs_focus for item in items)
    changed_count = sum(item.inputs_changed for item in items)
    pending_count = sum(
        item.decision_pending and not item.actionable_exception for item in items
    )
    approved_count = sum(
        item.current_decision is not None
        and item.current_decision.decision == ReviewDecision.Decision.APPROVED
        for item in items
    )
    rejected_count = sum(
        item.current_decision is not None
        and item.current_decision.decision == ReviewDecision.Decision.REJECTED
        for item in items
    )
    revisit_count = sum(
        item.current_decision is not None
        and item.current_decision.decision == ReviewDecision.Decision.REVISIT
        for item in items
    )
    exception_count = len(profile_exceptions) + sum(
        item.actionable_exception
        and item.assessment.shortlist_entry.candidate_id not in profile_candidate_ids
        for item in items
    )
    completed_count = sum(item.current_decision is not None for item in items)
    return AssessmentReviewQueue(
        items=tuple(items),
        total_count=len(items),
        attention_count=attention_count,
        focus_count=focus_count,
        changed_count=changed_count,
        routine_count=len(items) - focus_count,
        pending_count=pending_count,
        approved_count=approved_count,
        rejected_count=rejected_count,
        revisit_count=revisit_count,
        profile_exceptions=profile_exceptions,
        exception_count=exception_count,
        completed_count=completed_count,
    )


def build_assessment_review_item(
    *,
    assessment: MatchAssessment,
    user: User,
) -> AssessmentReviewItem:
    """Build currentness and exception state for an authorized assessment."""
    require_organization_access(user, assessment.organization)
    current_profile_id = (
        CandidateProfile.objects.filter(
            candidate=assessment.shortlist_entry.candidate,
            status=CandidateProfile.Status.CONFIRMED,
        )
        .order_by("-version", "-created_at", "-id")
        .values_list("pk", flat=True)
        .first()
    )
    assessment.current_profile_id = current_profile_id
    latest_decision = (
        ReviewDecision.objects.filter(shortlist_entry=assessment.shortlist_entry)
        .select_related("assessment", "created_by")
        .order_by("-version", "-created_at", "-id")
        .first()
    )
    item = _review_item(
        assessment,
        staleness=assess_match_run_staleness(
            run=assessment.shortlist_entry.match_run,
            user=user,
        ),
        latest_decision=latest_decision,
    )
    from matching.vacancy_reviews import vacancy_decision_states

    state = vacancy_decision_states(vacancy=assessment.requirements.vacancy).get(
        assessment.shortlist_entry.candidate_id
    )
    if state and state.decision.assessment_id == assessment.pk:
        item = replace(item, decision_inputs_changed=state.changed)
    if any(
        exception.profile.candidate_id == assessment.shortlist_entry.candidate_id
        for exception in _profile_review_exceptions(
            assessment.organization, assessment.requirements.vacancy
        )
    ):
        item = replace(item, profile_review_needed=True)
    return item
