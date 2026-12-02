"""Candidate decisions belong to a vacancy, independent of shortlist membership."""

from dataclasses import dataclass

from matching.models import MatchAssessment, ReviewDecision
from matching.staleness import candidate_input_signature, requirements_input_signature


@dataclass(frozen=True)
class VacancyDecisionState:
    decision: ReviewDecision
    changed: bool


def vacancy_decision_states(*, vacancy):
    """Derive current decisions without copying or rewriting historical records."""
    requirements = vacancy.current_requirements
    signature = requirements_input_signature(requirements) if requirements else ""
    decisions = (
        ReviewDecision.objects.for_organization(vacancy.organization)
        .filter(
            assessment__requirements__vacancy=vacancy,
            shortlist_entry__candidate__status="active",
            shortlist_entry__candidate__vacancy_considerations__vacancy=vacancy,
        )
        .select_related("assessment", "shortlist_entry__candidate")
        .prefetch_related(
            "shortlist_entry__candidate__profile_versions",
            "shortlist_entry__candidate__skill_records",
        )
        .order_by("-created_at", "-id")
        .distinct()
    )
    latest_assessments = {}
    for candidate_id, assessment_id in (
        MatchAssessment.objects.for_organization(vacancy.organization)
        .filter(requirements__vacancy=vacancy)
        .order_by("-created_at", "-id")
        .values_list("shortlist_entry__candidate_id", "pk")
    ):
        latest_assessments.setdefault(candidate_id, assessment_id)
    states = {}
    for decision in decisions:
        candidate = decision.shortlist_entry.candidate
        if candidate.pk in states:
            continue
        changed = (
            latest_assessments.get(candidate.pk) != decision.assessment_id
            or not decision.candidate_input_signature
            or not signature
            or decision.requirements_input_signature != signature
            or decision.candidate_input_signature
            != candidate_input_signature([candidate])
        )
        states[candidate.pk] = VacancyDecisionState(decision, changed)
    return states
