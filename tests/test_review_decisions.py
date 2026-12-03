from types import SimpleNamespace

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import override_settings
from django.urls import reverse

from candidates.models import CandidateSource
from candidates.services import delete_candidate, request_candidate_deletion
from matching.decisions import (
    assess_review_decision_eligibility,
    record_review_decision,
)
from matching.models import ReviewDecision
from outreach.models import OutreachDraft
from tests.test_match_ai_assessment import make_workspace
from tests.test_recruiter_review import create_assessment

pytestmark = pytest.mark.django_db


def decision_url(organization, assessment):
    return reverse(
        "matching:assessment-review-decide",
        args=[organization.slug, assessment.pk],
    )


def detail_url(organization, assessment):
    return reverse(
        "matching:assessment-review-detail",
        args=[organization.slug, assessment.pk],
    )


def queue_url(organization, *, scope=None):
    url = reverse("matching:assessment-review-queue", args=[organization.slug])
    return f"{url}?scope={scope}" if scope else url


def test_decisions_are_actor_attributed_versioned_and_immutable():
    user, _, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)

    approved = record_review_decision(
        assessment=assessment,
        user=user,
        decision=ReviewDecision.Decision.APPROVED,
        notes="Evidence checked against the confirmed profile.",
    )
    revisit = record_review_decision(
        assessment=assessment,
        user=user,
        decision=ReviewDecision.Decision.REVISIT,
        notes="Revisit after the recruiter verifies the stated uncertainty.",
    )

    assert approved.version == 1
    assert revisit.version == 2
    assert approved.assessment == assessment
    assert approved.shortlist_entry == entry
    assert approved.created_by == user
    assert approved.created_at is not None
    approved.notes = "Changed"
    with pytest.raises(ValidationError, match="immutable"):
        approved.save()


def test_decision_validation_requires_supported_choice_notes_and_matching_entry():
    user, _, _, _, profile, _, _, entry = make_workspace(username="owner")
    assessment = create_assessment(user, profile, entry)
    other_user, _, _, _, other_profile, _, _, other_entry = make_workspace(
        username="other"
    )
    other_assessment = create_assessment(other_user, other_profile, other_entry)

    with pytest.raises(ValidationError, match="supported recruiter decision"):
        record_review_decision(
            assessment=assessment,
            user=user,
            decision="automatic_reject",
            notes="Invalid choice",
        )
    with pytest.raises(ValidationError, match="recruiter notes"):
        record_review_decision(
            assessment=assessment,
            user=user,
            decision=ReviewDecision.Decision.REJECTED,
            notes="   ",
        )

    mismatched = ReviewDecision(
        shortlist_entry=entry,
        assessment=other_assessment,
        version=1,
        decision=ReviewDecision.Decision.REJECTED,
        notes="Cross-entry decision",
        created_by=user,
    )
    with pytest.raises(ValidationError, match="this shortlist entry"):
        mismatched.full_clean()
    assert ReviewDecision.objects.count() == 0


def test_candidate_needing_eligibility_review_cannot_receive_decision():
    user, _, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    type(entry).objects.filter(pk=entry.pk).update(filter_outcome="review")
    assessment.refresh_from_db()

    eligibility = assess_review_decision_eligibility(
        assessment=assessment,
        user=user,
    )

    assert eligibility.can_record is False
    assert "confirmed, eligible candidate" in eligibility.reason
    with pytest.raises(ValidationError, match="confirmed, eligible candidate"):
        record_review_decision(
            assessment=assessment,
            user=user,
            decision=ReviewDecision.Decision.APPROVED,
            notes="Should remain blocked.",
        )


def test_older_assessment_and_changed_inputs_cannot_receive_current_decision():
    user, _, candidate, _, profile, _, _, entry = make_workspace()
    older = create_assessment(user, profile, entry, score=70)
    latest = create_assessment(user, profile, entry, score=82)

    older_eligibility = assess_review_decision_eligibility(
        assessment=older,
        user=user,
    )
    assert older_eligibility.can_record is False
    assert "latest assessment" in older_eligibility.reason
    with pytest.raises(ValidationError, match="latest assessment"):
        record_review_decision(
            assessment=older,
            user=user,
            decision=ReviewDecision.Decision.APPROVED,
            notes="Attempted against old evidence",
        )

    candidate.location = "Changed after assessment"
    candidate.save(update_fields=("location", "updated_at"))
    latest_eligibility = assess_review_decision_eligibility(
        assessment=latest,
        user=user,
    )
    assert latest_eligibility.can_record is False
    assert "shortlist inputs changed" in latest_eligibility.reason
    with pytest.raises(ValidationError, match="shortlist inputs changed"):
        record_review_decision(
            assessment=latest,
            user=user,
            decision=ReviewDecision.Decision.REJECTED,
            notes="Attempted against stale evidence",
        )
    assert ReviewDecision.objects.count() == 0


def test_recruiter_records_individual_decision_and_queue_updates(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    client.force_login(user)

    get_response = client.get(decision_url(organization, assessment))
    detail_before = client.get(detail_url(organization, assessment))
    post_response = client.post(
        decision_url(organization, assessment),
        {
            "decision": ReviewDecision.Decision.APPROVED,
            "notes": "The recruiter inspected the supplied evidence.",
        },
        follow=True,
    )
    exception_queue = client.get(queue_url(organization))
    pending_queue = client.get(queue_url(organization, scope="pending"))
    completed_queue = client.get(queue_url(organization, scope="completed"))
    content = post_response.content.decode()
    before_content = detail_before.content.decode()
    expected_vacancy_url = reverse(
        "vacancies:vacancy-detail",
        args=[organization.slug, assessment.requirements.vacancy_id],
    )

    assert get_response.status_code == 405
    assert detail_before.status_code == 200
    assert "Your decision" in before_content
    assert before_content.count('name="decision"') == 3
    assert before_content.index('class="field decision-notes-field"') < (
        before_content.index('class="decision-action-buttons"')
    )
    assert post_response.status_code == 200
    saved_url = (
        detail_url(organization, assessment) + "?decision=1#assessment-review-title"
    )
    assert post_response.redirect_chain == [(saved_url, 302)]
    assert post_response.context["assessment"].pk == assessment.pk
    assert post_response.context["review_continue_url"] == expected_vacancy_url
    assert "Decision version" not in content
    assert "Review complete for the current candidate list" in content
    assert '<dialog class="email-decision-dialog"' in content
    assert "data-continue-review" in content
    assert "Finish reviewing" in content
    assert "Finished reviewing" in content
    assert "candidate-email-link" not in content
    assert 'class="vacancy-review-toolbar"' not in content
    emails_url = reverse(
        "outreach:vacancy-emails",
        args=[organization.slug, assessment.requirements.vacancy_id],
    )
    assert f'href="{emails_url}"' in content
    assert "review-interactions.js" in content
    assert detail_url(organization, assessment) not in exception_queue.content.decode()
    assert "No candidates in this view" in pending_queue.content.decode()
    assert "Decision: Approved" in completed_queue.content.decode()
    decision = ReviewDecision.objects.get()
    assert decision.created_by == user
    assert decision.assessment == assessment
    assert not OutreachDraft.objects.exists()


def test_approval_uses_visible_standard_note_when_notes_are_blank(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    client.force_login(user)

    response = client.post(
        decision_url(organization, assessment),
        {"decision": ReviewDecision.Decision.APPROVED, "notes": ""},
    )

    decision = ReviewDecision.objects.get()
    assert response.status_code == 302
    assert decision.notes == "Reviewed the current assessment and supporting evidence."


def test_saved_decision_opens_next_eligible_candidate(client, monkeypatch):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    next_item = SimpleNamespace(
        assessment=SimpleNamespace(pk=999),
        decision_pending=True,
        inputs_changed=False,
    )
    monkeypatch.setattr(
        "matching.views.build_assessment_review_queue",
        lambda **_kwargs: SimpleNamespace(items=(next_item,)),
    )
    client.force_login(user)

    response = client.post(
        decision_url(organization, assessment),
        {
            "decision": ReviewDecision.Decision.REVISIT,
            "notes": "Verify availability next week.",
        },
    )

    assert response.status_code == 302
    assert (
        response.url
        == detail_url(organization, assessment) + "?decision=1#assessment-review-title"
    )
    saved_page = client.get(response.url)
    assert saved_page.context["assessment"].pk == assessment.pk
    assert saved_page.context["review_continue_url"] == (
        reverse("matching:assessment-review-detail", args=[organization.slug, 999])
        + "?previous=1#assessment-review-title"
    )
    assert "data-continue-review" in saved_page.content.decode()


@pytest.mark.parametrize(
    "decision_value",
    [ReviewDecision.Decision.REJECTED, ReviewDecision.Decision.REVISIT],
)
def test_reject_and_revisit_require_a_reason(client, decision_value):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    client.force_login(user)

    response = client.post(
        decision_url(organization, assessment),
        {"decision": decision_value, "notes": ""},
        follow=True,
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert not response.redirect_chain
    assert "Add a short reason for this decision." in content
    assert content.index('id="decision-section"') < content.index(
        "Add a short reason for this decision."
    )
    assert 'data-page-focus tabindex="-1"' in content
    assert "confirmation-focus.js" in content
    assert response.context["decision_form"].is_bound
    assert not ReviewDecision.objects.exists()


@override_settings(
    AI_GATEWAY_FACTORY="tests.test_outreach_drafts.ConfiguredOutreachGateway"
)
def test_approval_keeps_email_preparation_optional(client):
    user, organization, candidate, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    CandidateSource.objects.create(
        candidate=candidate,
        source_type=CandidateSource.SourceType.MANUAL_ENTRY,
        source_name="Synthetic permitted source",
        lawful_basis=CandidateSource.LawfulBasis.LEGITIMATE_INTERESTS,
        consent_status=CandidateSource.ConsentStatus.NOT_REQUIRED,
        contact_permission=CandidateSource.ContactPermission.PERMITTED,
        recorded_by=user,
    )
    client.force_login(user)

    decision_response = client.post(
        decision_url(organization, assessment),
        {
            "decision": ReviewDecision.Decision.APPROVED,
            "notes": "The recruiter approved this candidate.",
        },
        follow=True,
    )
    decision = ReviewDecision.objects.get()
    review_response = client.get(detail_url(organization, assessment))

    assert not OutreachDraft.objects.exists()
    assert "Prepare outreach email" in review_response.content.decode()
    assert decision_response.redirect_chain == [
        (
            detail_url(organization, assessment)
            + "?decision=1#assessment-review-title",
            302,
        )
    ]

    response = client.post(
        reverse(
            "outreach:outreach-draft-generate",
            args=[organization.slug, decision.pk],
        ),
        follow=True,
    )
    draft = OutreachDraft.objects.get()
    draft_url = reverse(
        "outreach:outreach-draft-detail",
        args=[organization.slug, draft.pk],
    )
    content = response.content.decode()

    assert response.redirect_chain == [(draft_url, 302)]
    assert "Email composer" in content
    assert candidate.email in content
    assert "Contact allowed" in content
    assert "Open in email app" in content
    assert draft.review_decision == decision


@pytest.mark.parametrize(
    "decision_value",
    [ReviewDecision.Decision.REJECTED, ReviewDecision.Decision.REVISIT],
)
def test_non_approval_save_focuses_current_state_and_returns_to_queue(
    client,
    decision_value,
):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    client.force_login(user)

    response = client.post(
        decision_url(organization, assessment),
        {
            "decision": decision_value,
            "notes": "The recruiter recorded the individual review outcome.",
        },
        follow=True,
    )
    content = response.content.decode()

    expected_vacancy_url = reverse(
        "vacancies:vacancy-detail",
        args=[organization.slug, assessment.requirements.vacancy_id],
    )
    assert response.redirect_chain == [
        (
            detail_url(organization, assessment)
            + "?decision=1#assessment-review-title",
            302,
        )
    ]
    assert response.context["review_continue_url"] == expected_vacancy_url
    assert "Review complete for the current candidate list" in content
    assert ReviewDecision.objects.get().decision == decision_value


def test_decision_on_older_assessment_is_not_carried_to_new_version(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    first = create_assessment(user, profile, entry, score=70)
    record_review_decision(
        assessment=first,
        user=user,
        decision=ReviewDecision.Decision.APPROVED,
        notes="Approved against assessment version one.",
    )
    latest = create_assessment(user, profile, entry, score=82)
    client.force_login(user)

    pending_queue = client.get(queue_url(organization))
    content = pending_queue.content.decode()

    assert pending_queue.status_code == 200
    assert f"Assessment v{latest.version}" in content
    assert "Decision pending" in content
    assert "Earlier assessment has a decision" in content
    assert detail_url(organization, latest) in content


def test_invalid_and_cross_organization_decision_routes_save_nothing(client):
    owner, organization, _, _, profile, _, _, entry = make_workspace(username="owner")
    assessment = create_assessment(owner, profile, entry)
    outsider, other_organization, *_ = make_workspace(username="outsider")
    client.force_login(outsider)

    hidden = client.post(
        decision_url(organization, assessment),
        {"decision": "approved", "notes": "Should not save"},
    )
    mismatched = client.post(
        decision_url(other_organization, assessment),
        {"decision": "approved", "notes": "Should not save"},
    )

    assert hidden.status_code == 404
    assert mismatched.status_code == 404
    with pytest.raises(PermissionDenied):
        record_review_decision(
            assessment=assessment,
            user=outsider,
            decision=ReviewDecision.Decision.APPROVED,
            notes="Should not save",
        )
    assert ReviewDecision.objects.count() == 0


def test_candidate_deletion_removes_decisions_with_private_match_history(
    settings,
    tmp_path,
):
    settings.MEDIA_ROOT = tmp_path
    user, _, candidate, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    record_review_decision(
        assessment=assessment,
        user=user,
        decision=ReviewDecision.Decision.REJECTED,
        notes="Synthetic deletion test decision.",
    )

    request_candidate_deletion(candidate=candidate, user=user)
    delete_candidate(candidate=candidate, user=user)

    assert ReviewDecision.objects.count() == 0


def test_invalid_changed_decision_keeps_editor_open_and_note(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    record_review_decision(
        assessment=assessment,
        user=user,
        decision=ReviewDecision.Decision.APPROVED,
        notes="Reviewed evidence",
    )
    client.force_login(user)
    note = "Follow up " * 230
    response = client.post(
        decision_url(organization, assessment),
        {"decision": "revisit", "notes": note},
    )
    content = response.content.decode()
    assert response.status_code == 200
    assert '<details class="change-decision" open>' in content
    assert response.context["decision_form"]["notes"].value() == note
    assert response.context["decision_form"].errors["notes"]
    assert ReviewDecision.objects.count() == 1


def test_next_review_page_marks_candidate_name_for_focus(client):
    user, organization, candidate, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    client.force_login(user)
    response = client.get(detail_url(organization, assessment), {"previous": "1"})
    content = response.content.decode()
    assert (
        '<h1 id="assessment-review-title" data-review-candidate-heading '
        f'tabindex="-1">{candidate.full_name}</h1>' in content
    )
    assert "review-interactions.js?v=mt069" in content
