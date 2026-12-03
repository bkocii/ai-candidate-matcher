import pytest
from django.core.exceptions import PermissionDenied
from django.urls import reverse

from candidates.models import CandidateProfile
from matching.ai_assessment import MatchAssessmentOutput, assess_shortlist_entry
from matching.review import build_assessment_review_queue
from tests.test_match_ai_assessment import (
    CV_TEXT,
    RecordingGateway,
    make_workspace,
    output_for_context,
)

pytestmark = pytest.mark.django_db


def queue_url(organization, *, scope=None):
    url = reverse("matching:assessment-review-queue", args=[organization.slug])
    return f"{url}?scope={scope}" if scope else url


def detail_url(organization, assessment):
    return reverse(
        "matching:assessment-review-detail",
        args=[organization.slug, assessment.pk],
    )


def create_assessment(user, profile, entry, *, score=82):
    from matching.ai_assessment import build_assessment_context

    context = build_assessment_context(entry=entry, profile=profile)
    return assess_shortlist_entry(
        entry=entry,
        user=user,
        gateway=RecordingGateway(output_for_context(context, score=score)),
    ).assessment


def test_review_queue_filters_counts_and_navigation_by_vacancy(client):
    from candidates.models import Candidate, CandidateDocument
    from matching.scoring import generate_shortlist
    from matching.services import sync_requirement_skills
    from tests.vacancy_candidate_helpers import associate_candidate_with_vacancy
    from vacancies.models import Vacancy, VacancyRequirements
    from vacancies.services import confirm_requirements_draft

    user, organization, candidate, document, profile, vacancy, _, entry = (
        make_workspace()
    )
    other = Vacancy.objects.create(
        organization=organization,
        title="Other vacancy",
        description="Python",
        created_by=user,
    )
    requirements = VacancyRequirements.objects.create(
        vacancy=other,
        version=1,
        source_description="Python",
        summary="Python role",
        must_have_skills=["Python"],
        created_by=user,
    )
    sync_requirement_skills(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    associate_candidate_with_vacancy(candidate=candidate, vacancy=other, user=user)
    other_run = generate_shortlist(requirements=requirements, user=user)
    other_entry = other_run.entries.get()
    first = create_assessment(user, profile, entry)
    second = create_assessment(user, profile, other_entry)

    unrelated = Candidate.objects.create(
        organization=organization, full_name="Unlinked draft", created_by=user
    )
    unrelated_document = CandidateDocument.objects.create(
        candidate=unrelated,
        original_filename="unlinked.pdf",
        file="candidate_documents/unlinked.pdf",
        document_type="cv",
        content_type="application/pdf",
        size_bytes=10,
        sha256="d" * 64,
        extraction_status="succeeded",
        extracted_text="Employment dates require review.",
        extracted_at=document.extracted_at,
        uploaded_by=user,
    )
    CandidateProfile.objects.create(
        candidate=unrelated,
        source_document=unrelated_document,
        version=1,
        source_document_sha256=unrelated_document.sha256,
        source_text_sha256="f" * 64,
        ambiguities=["Dates need review"],
        created_by=user,
    )

    all_reviews = build_assessment_review_queue(organization=organization, user=user)
    assert {item.assessment.pk for item in all_reviews.items} == {first.pk, second.pk}
    assert len(all_reviews.profile_exceptions) == 1
    scoped = build_assessment_review_queue(
        organization=organization, user=user, vacancy=vacancy
    )
    assert [item.assessment.pk for item in scoped.items] == [first.pk]
    assert scoped.total_count == 1
    assert scoped.pending_count == 0
    assert scoped.exception_count == 1
    assert not scoped.profile_exceptions
    client.force_login(user)
    response = client.get(
        queue_url(organization), {"vacancy": vacancy.pk, "scope": "exceptions"}
    )
    content = response.content.decode()
    assert response.context["selected_vacancy"] == vacancy
    assert [item.assessment.pk for item in response.context["page"].object_list] == [
        first.pk
    ]
    assert f"?scope=exceptions&amp;vacancy={vacancy.pk}" in content
    assert "Back to vacancy" in content
    assert 'name="vacancy"' in content
    assert "data-auto-review-filter" in content
    assert "review-interactions.js" in content
    assert "<noscript>" in content
    response = client.post(
        reverse(
            "matching:assessment-review-decide", args=[organization.slug, first.pk]
        ),
        {"decision": "revisit", "notes": "Review availability later."},
    )
    assert (
        response.url
        == detail_url(organization, first) + "?decision=1#assessment-review-title"
    )


def test_review_vacancy_filter_rejects_cross_tenant_and_invalid_ids(client):
    user, organization, *_ = make_workspace()
    _, _, _, _, _, other, *_ = make_workspace(username="other-review")
    client.force_login(user)
    for value in (other.pk, "invalid", str(2**64)):
        assert (
            client.get(queue_url(organization), {"vacancy": value}).status_code == 404
        )


def routine_output(context) -> MatchAssessmentOutput:
    evidence_id = context.candidate_evidence[0].identifier
    return MatchAssessmentOutput.model_validate(
        {
            "score": 90,
            "summary": "Every requirement has supplied supporting evidence.",
            "requirement_assessments": [
                {
                    "requirement_id": requirement.identifier,
                    "outcome": "match",
                    "candidate_evidence_ids": [evidence_id],
                    "explanation": "The supplied evidence supports this requirement.",
                }
                for requirement in context.requirements
            ],
            "review_recommendation": "The recruiter should inspect the evidence.",
        }
    )


def test_review_queue_has_safe_empty_state_and_navigation(client):
    user, organization, *_ = make_workspace()
    client.force_login(user)

    response = client.get(queue_url(organization))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Candidate reviews" in content
    assert 'href="?scope=exceptions" aria-current="page"' in content
    assert "No assessments are ready for review" in content
    assert "Confirmed candidate profiles can be reused across vacancies" in content
    assert queue_url(organization) in content


def test_review_queue_surfaces_latest_draft_profile_exception(client):
    user, organization, candidate, _, profile, *_ = make_workspace()
    CandidateProfile.objects.filter(pk=profile.pk).update(
        status=CandidateProfile.Status.DRAFT,
        confirmed_by=None,
        confirmed_at=None,
    )
    client.force_login(user)

    response = client.get(queue_url(organization))
    content = response.content.decode()

    assert "Profile exceptions" in content
    assert candidate.full_name in content
    assert "extracted detail" in content
    assert "Check profile" in content


def test_queue_consolidates_versions_and_prioritizes_evidence_exceptions(client):
    user, organization, candidate, _, profile, _, _, entry = make_workspace()
    first = create_assessment(user, profile, entry, score=70)
    latest = create_assessment(user, profile, entry, score=82)
    client.force_login(user)

    response = client.get(queue_url(organization))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Exceptions</span><strong>1" in content
    assert "Routine review</span><strong>0" in content
    assert "Assessment v2" in content
    assert "Assessment v1" not in content
    assert "1 gap" in content
    assert "uncertaint" in content
    assert "AI assessment" in content
    assert "Green · 82/100" in content
    assert "Review candidate" in content
    assert "Internal decision notes are never candidate-facing email content" in content
    assert detail_url(organization, latest) in content
    assert detail_url(organization, first) not in content
    assert candidate.email not in content
    assert CV_TEXT not in content


def test_routine_assessment_is_compact_but_remains_inspectable(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    CandidateProfile.objects.filter(pk=profile.pk).update(ambiguities=[])
    entry.discovery_signals = [
        {"signal": "role_family", "status": "matched"},
        {"signal": "seniority", "status": "matched"},
    ]
    entry.save(update_fields=("discovery_signals",))
    profile.refresh_from_db()
    from matching.ai_assessment import build_assessment_context

    context = build_assessment_context(entry=entry, profile=profile)
    assessment = assess_shortlist_entry(
        entry=entry,
        user=user,
        gateway=RecordingGateway(routine_output(context)),
    ).assessment
    client.force_login(user)

    focused = client.get(queue_url(organization, scope="exceptions"))
    all_items = client.get(queue_url(organization, scope="all"))

    assert "No candidates in this view" in focused.content.decode()
    assert "No recorded exception" in all_items.content.decode()
    assert detail_url(organization, assessment) in all_items.content.decode()


def test_default_exception_scope_hides_routine_pending_assessment(client):
    user, organization, _, _, profile, _, _, entry = make_workspace()
    CandidateProfile.objects.filter(pk=profile.pk).update(ambiguities=[])
    entry.discovery_signals = [
        {"signal": "role_family", "status": "matched"},
        {"signal": "seniority", "status": "matched"},
    ]
    entry.save(update_fields=("discovery_signals",))
    profile.refresh_from_db()
    from matching.ai_assessment import build_assessment_context

    context = build_assessment_context(entry=entry, profile=profile)
    assessment = assess_shortlist_entry(
        entry=entry,
        user=user,
        gateway=RecordingGateway(routine_output(context)),
    ).assessment
    client.force_login(user)

    response = client.get(queue_url(organization))
    pending = client.get(queue_url(organization, scope="pending"))
    content = response.content.decode()

    assert response.status_code == 200
    assert "Exceptions</span><strong>0" in content
    assert detail_url(organization, assessment) not in content
    assert detail_url(organization, assessment) in pending.content.decode()


def test_changed_inputs_are_visible_and_assessment_detail_keeps_history(client):
    user, organization, candidate, _, profile, vacancy, run, entry = make_workspace()
    first = create_assessment(user, profile, entry, score=70)
    latest = create_assessment(user, profile, entry, score=82)
    candidate.location = "Changed after assessment"
    candidate.save(update_fields=("location", "updated_at"))
    client.force_login(user)

    queue_response = client.get(queue_url(organization, scope="changed"))
    detail_response = client.get(detail_url(organization, latest))
    queue_content = queue_response.content.decode()
    detail_content = detail_response.content.decode()

    assert queue_response.status_code == 200
    assert "Inputs changed" in queue_content
    assert detail_response.status_code == 200
    assert "Inspect as historical assessment" in detail_content
    assert (
        "vacancy candidate set or candidate matching evidence changed" in detail_content
    )
    assert "Matches" in detail_content
    assert "Gaps" in detail_content
    assert "Verify" in detail_content
    assert "Profile exceptions" in detail_content
    assert '<details class="assessment-finding-group" open>' not in detail_content
    assert "Decision history" in detail_content
    assert "Assessment history" in detail_content
    assert f"Version {latest.version}" in detail_content
    assert f"Version {first.version}" in detail_content
    assert (
        reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk])
        in detail_content
    )
    assert candidate.email not in detail_content
    assert CV_TEXT not in detail_content


def test_review_routes_and_service_do_not_disclose_another_organization(client):
    owner, organization, _, _, profile, _, _, entry = make_workspace(username="owner")
    assessment = create_assessment(owner, profile, entry)
    outsider, other_organization, *_ = make_workspace(username="outsider")
    client.force_login(outsider)

    queue_response = client.get(queue_url(organization))
    detail_response = client.get(detail_url(organization, assessment))
    mismatched_response = client.get(detail_url(other_organization, assessment))

    assert queue_response.status_code == 404
    assert detail_response.status_code == 404
    assert mismatched_response.status_code == 404
    with pytest.raises(PermissionDenied):
        build_assessment_review_queue(organization=organization, user=outsider)


def test_review_queue_consolidates_candidate_across_shortlist_runs(client):
    from django.utils import timezone

    from matching.models import MatchAssessment
    from matching.scoring import generate_shortlist

    user, organization, _, _, profile, vacancy, requirements, entry = make_workspace()
    first = create_assessment(user, profile, entry, score=70)
    old_high_version = create_assessment(user, profile, entry, score=75)
    new_run = generate_shortlist(requirements=requirements, user=user)
    new_entry = new_run.entries.get()
    latest = create_assessment(user, profile, new_entry, score=90)
    assert old_high_version.version > latest.version

    # Assessment versions restart for each entry; timestamps and IDs determine
    # the latest assessment across runs, even when timestamps are identical.
    MatchAssessment.objects.filter(pk__in=[old_high_version.pk, latest.pk]).update(
        created_at=timezone.now()
    )
    for selected_vacancy in (None, vacancy):
        queue = build_assessment_review_queue(
            organization=organization, user=user, vacancy=selected_vacancy
        )
        assert [item.assessment.pk for item in queue.items] == [latest.pk]
        assert queue.total_count == queue.exception_count == 1
        assert queue.pending_count == 0
        assert queue.completed_count == 0

    client.force_login(user)
    response = client.get(queue_url(organization), {"scope": "all"})
    content = response.content.decode()
    assert detail_url(organization, latest) in content
    assert detail_url(organization, first) not in content
    assert detail_url(organization, old_high_version) not in content
    assert client.get(detail_url(organization, first)).status_code == 200
    assert (
        MatchAssessment.objects.filter(
            pk__in=[first.pk, old_high_version.pk, latest.pk]
        ).count()
        == 3
    )

    # A new run without a completed assessment must not remove the last result.
    generate_shortlist(requirements=requirements, user=user)
    queue = build_assessment_review_queue(organization=organization, user=user)
    assert [item.assessment.pk for item in queue.items] == [latest.pk]


def test_review_tabs_are_exclusive_when_approved_inputs_change(client):
    from matching.decisions import record_review_decision

    user, organization, candidate, _, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    decision = record_review_decision(
        assessment=assessment, user=user, decision="approved", notes="Reviewed evidence"
    )
    client.force_login(user)
    link = detail_url(organization, assessment)
    assert (
        link in client.get(queue_url(organization, scope="completed")).content.decode()
    )
    assert (
        link
        not in client.get(queue_url(organization, scope="exceptions")).content.decode()
    )
    assert (
        link
        not in client.get(queue_url(organization, scope="pending")).content.decode()
    )
    candidate.location = "Peja"
    candidate.save()
    exceptions = client.get(queue_url(organization, scope="exceptions"))
    assert link in exceptions.content.decode()
    assert (
        link
        not in client.get(queue_url(organization, scope="completed")).content.decode()
    )
    assert (
        link
        not in client.get(queue_url(organization, scope="pending")).content.decode()
    )
    assert exceptions.context["queue"].approved_count == 0
    assert exceptions.context["queue"].completed_count == 0
    assert decision.pk == entry.review_decisions.get().pk


def test_profile_exception_has_one_active_review_card_and_no_completed_approval(client):
    from matching.decisions import record_review_decision

    user, organization, candidate, document, profile, _, _, entry = make_workspace()
    assessment = create_assessment(user, profile, entry)
    record_review_decision(
        assessment=assessment, user=user, decision="approved", notes="Reviewed"
    )
    draft = CandidateProfile.objects.create(
        candidate=candidate,
        source_document=document,
        version=2,
        source_document_sha256=profile.source_document_sha256,
        source_text_sha256=profile.source_text_sha256,
        ambiguities=["Check dates"],
        created_by=user,
    )
    client.force_login(user)
    response = client.get(queue_url(organization, scope="exceptions"))
    assert response.context["queue"].exception_count == 1
    assert not response.context["page"].object_list
    assert response.context["profile_exceptions"][0].profile == draft
    assert response.context["queue"].completed_count == 0
    assert (
        detail_url(organization, assessment)
        not in client.get(queue_url(organization, scope="completed")).content.decode()
    )
