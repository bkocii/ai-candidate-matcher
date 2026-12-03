import importlib

import pytest
from django.apps import apps
from django.urls import reverse

from matching.decisions import record_review_decision
from matching.models import ReviewDecision
from matching.review import build_assessment_review_queue
from matching.scoring import generate_shortlist
from matching.vacancy_reviews import vacancy_decision_states
from operations.services import queue_shortlist_assessment_batch
from tests.test_background_jobs import _add_skill_only_candidate
from tests.test_match_ai_assessment import make_workspace
from tests.test_recruiter_review import create_assessment

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("decision_value", ["approved", "rejected", "revisit"])
def test_new_candidate_preserves_decisions_and_only_new_candidate_is_assessed(
    client, decision_value
):
    user, organization, candidate, _, profile, vacancy, run, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision=decision_value, notes="Reviewed"
    )
    new_candidate, _ = _add_skill_only_candidate(
        user=user, organization=organization, vacancy=vacancy
    )
    new_run = generate_shortlist(requirements=run.requirements, user=user)
    state = vacancy_decision_states(vacancy=vacancy)[candidate.pk]
    assert state.decision == decision
    assert not state.changed
    job = queue_shortlist_assessment_batch(run=new_run, user=user).job
    assert list(job.tasks.values_list("target_id", flat=True)) == [
        new_run.entries.get(candidate=new_candidate).pk
    ]
    queue = build_assessment_review_queue(
        organization=organization, user=user, vacancy=vacancy
    )
    assert queue.pending_count == queue.changed_count == 0
    assert queue.completed_count == 1
    client.force_login(user)
    url = reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk])
    response = client.get(url)
    assert [e.candidate_id for e in response.context["visible_review_entries"]] == [
        new_candidate.pk
    ]
    response = client.get(url, {"candidates": decision_value})
    assert [e.candidate_id for e in response.context["visible_review_entries"]] == [
        candidate.pk
    ]
    assert "View review" in response.content.decode()
    assert ReviewDecision.objects.count() == 1


def test_changed_candidate_returns_to_review_with_previous_decision_visible(client):
    user, organization, candidate, _, profile, vacancy, run, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision="rejected", notes="Reviewed"
    )
    candidate.location = "Peja"
    candidate.save()
    generate_shortlist(requirements=run.requirements, user=user)
    assert vacancy_decision_states(vacancy=vacancy)[candidate.pk].changed
    client.force_login(user)
    response = client.get(
        reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk])
    )
    row = response.context["visible_review_entries"][0]
    assert row.previous_review_decision == decision
    assert row.changed_since_decision
    assert row.is_current_shortlist_entry
    assert f'class="vacancy-rank">#{row.rank}</span>' in response.content.decode()
    assert "Previously rejected" in response.content.decode()
    assert 'class="previous-decision-link"' in response.content.decode()
    assert "Changed since decision" in response.content.decode()
    assert "View previous decision" in response.content.decode()


def test_migration_only_preserves_legacy_decisions_with_verifiable_run_inputs():
    user, organization, candidate, _, profile, vacancy, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision="approved", notes="Reviewed"
    )
    ReviewDecision.objects.filter(pk=decision.pk).update(
        candidate_input_signature="", requirements_input_signature=""
    )
    migration = importlib.import_module(
        "matching.migrations.0010_reviewdecision_candidate_input_signature_and_more"
    )
    _add_skill_only_candidate(user=user, organization=organization, vacancy=vacancy)
    migration.preserve_verified_existing_decisions(apps, None)
    assert not vacancy_decision_states(vacancy=vacancy)[candidate.pk].changed
    ReviewDecision.objects.filter(pk=decision.pk).update(
        candidate_input_signature="", requirements_input_signature=""
    )
    candidate.location = "Peja"
    candidate.save()
    migration.preserve_verified_existing_decisions(apps, None)
    assert vacancy_decision_states(vacancy=vacancy)[candidate.pk].changed


def test_decided_candidate_outside_new_shortlist_remains_in_status_tab(client):
    user, organization, candidate, _, profile, vacancy, run, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision="approved", notes="Reviewed"
    )
    new_run = generate_shortlist(requirements=run.requirements, user=user)
    new_run.entries.all().delete()
    client.force_login(user)
    response = client.get(
        reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk]),
        {"candidates": "approved"},
    )
    assert [e.candidate_id for e in response.context["visible_review_entries"]] == [
        candidate.pk
    ]
    assert (
        response.context["visible_review_entries"][0].current_review_decision
        == decision
    )
    assert not response.context["visible_review_entries"][0].is_current_shortlist_entry
    assert 'class="vacancy-rank"' not in response.content.decode()


def test_changed_requirements_return_decided_candidate_to_review():
    from matching.services import sync_requirement_skills
    from vacancies.services import (
        confirm_requirements_draft,
        create_next_requirements_draft,
    )

    user, _, candidate, _, profile, vacancy, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    record_review_decision(
        assessment=assessment, user=user, decision="approved", notes="Reviewed"
    )
    draft, _ = create_next_requirements_draft(vacancy=vacancy, user=user)
    sync_requirement_skills(requirements=draft, user=user)
    confirm_requirements_draft(requirements=draft, user=user)
    vacancy.refresh_from_db()
    assert vacancy_decision_states(vacancy=vacancy)[candidate.pk].changed


def test_excluded_candidate_with_previous_decision_is_not_duplicated_in_shortlist(
    client,
):
    from tests.test_matching_filtering import add_location_rule
    from vacancies.services import (
        confirm_requirements_draft,
        create_next_requirements_draft,
    )

    user, organization, candidate, _, profile, vacancy, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision="rejected", notes="Reviewed"
    )
    draft, _ = create_next_requirements_draft(vacancy=vacancy, user=user)
    add_location_rule(requirements=draft, user=user, expected_value="Peja")
    confirm_requirements_draft(requirements=draft, user=user)
    generate_shortlist(requirements=draft, user=user)
    client.force_login(user)
    response = client.get(
        reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk])
    )
    assert response.context["visible_review_entries"] == []
    assert response.context["pending_review_count"] == 0
    attention = response.context["candidate_attention"]
    assert len(attention) == 1
    assert attention[0]["previous_review_decision"] == decision
    content = response.content.decode()
    assert "View previous decision (historical)" in content
    assert f"?candidate={candidate.pk}#candidate-{candidate.pk}" in content
    assert "View previous review" not in content
