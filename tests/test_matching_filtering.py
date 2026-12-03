from decimal import Decimal

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse
from django.utils import timezone

from accounts.models import OrganizationMembership, User
from candidates.models import Candidate, CandidateDocument, CandidateProfile
from matching.evaluation import (
    FilterOutcome,
    RuleOutcome,
    evaluate_candidate_constraints,
    filter_candidates,
)
from matching.models import HardConstraintRule
from matching.services import (
    assign_candidate_skill,
    create_hard_constraint_rule,
    sync_requirement_skills,
)
from organizations.models import Organization
from tests.vacancy_candidate_helpers import (
    associate_candidate_with_vacancy,
    associate_organization_candidates_with_vacancy,
)
from vacancies.models import Vacancy, VacancyRequirements
from vacancies.services import (
    confirm_requirements_and_open_vacancy,
    confirm_requirements_draft,
)

pytestmark = pytest.mark.django_db


def add_confirmed_profile(
    *, candidate: Candidate, user: User, languages=None
) -> CandidateProfile:
    document = CandidateDocument.objects.create(
        candidate=candidate,
        document_type=CandidateDocument.DocumentType.CV,
        original_filename=f"candidate-{candidate.pk}.pdf",
        file=f"candidate_documents/candidate-{candidate.pk}.pdf",
        content_type="application/pdf",
        size_bytes=12,
        sha256="a" * 64,
        extraction_status=CandidateDocument.ExtractionStatus.SUCCEEDED,
        extracted_text="Synthetic confirmed CV.",
        extracted_at=timezone.now(),
        uploaded_by=user,
    )
    return CandidateProfile.objects.create(
        candidate=candidate,
        source_document=document,
        version=1,
        status=CandidateProfile.Status.CONFIRMED,
        source_document_sha256=document.sha256,
        source_text_sha256="b" * 64,
        confirmed_by=user,
        confirmed_at=timezone.now(),
        created_by=user,
        languages=languages or [],
    )


def make_workspace(*, username: str = "recruiter") -> tuple[User, Organization]:
    user = User.objects.create_user(username=username, password="test-password")
    organization = Organization.objects.create(
        name=f"{username.title()} Organization",
        slug=f"{username}-organization",
    )
    OrganizationMembership.objects.create(
        user=user,
        organization=organization,
        role=OrganizationMembership.Role.RECRUITER,
    )
    return user, organization


def make_requirements(
    *,
    organization: Organization,
    user: User,
) -> tuple[Vacancy, VacancyRequirements]:
    vacancy = Vacancy.objects.create(
        organization=organization,
        title="Backend Engineer",
        description="Python role in Prishtina.",
        created_by=user,
    )
    requirements = VacancyRequirements.objects.create(
        vacancy=vacancy,
        version=1,
        source_description=vacancy.description,
        summary="Synthetic backend role",
        must_have_skills=["Python"],
        created_by=user,
    )
    sync_requirement_skills(requirements=requirements, user=user)
    return vacancy, requirements


def add_required_skill_rule(
    *,
    requirements: VacancyRequirements,
    user: User,
    position: int = 1,
) -> HardConstraintRule:
    return create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.REQUIRED_SKILL,
        source_text="Python is mandatory.",
        skill_label="Python",
        position=position,
    )


@pytest.mark.parametrize(
    "expected",
    [
        "English B2",
        "English at B2 level or higher",
        "English (B2)",
        "English at least B2",
        "English: B2 minimum",
        "English B2+",
    ],
)
def test_parse_explicit_language_minimum(expected):
    from matching.language_levels import parse_language_minimum

    assert parse_language_minimum(expected) == ("english", "B2")


@pytest.mark.parametrize(
    ("proficiency", "outcome"),
    [
        ("A1", RuleOutcome.FAILED),
        ("A2", RuleOutcome.FAILED),
        ("B1", RuleOutcome.FAILED),
        ("B2", RuleOutcome.PASSED),
        ("C1", RuleOutcome.PASSED),
        ("C2", RuleOutcome.PASSED),
        ("working knowledge", RuleOutcome.UNKNOWN),
        ("fluent", RuleOutcome.UNKNOWN),
        ("", RuleOutcome.UNKNOWN),
        ("B1-B2", RuleOutcome.UNKNOWN),
    ],
)
def test_cefr_language_minimum_uses_ordered_levels(proficiency, outcome):
    expected = "English at B2 level or higher"
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.LANGUAGE,
        source_text=expected,
        expected_value=expected,
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization, full_name="Language Candidate", created_by=user
    )
    add_confirmed_profile(
        candidate=candidate,
        user=user,
        languages=[
            {
                "language": "English",
                "proficiency": proficiency,
                "evidence": f"English: {proficiency}",
            }
        ],
    )

    result = evaluate_candidate_constraints(
        requirements=requirements, candidate=candidate, user=user
    )

    assert result.rule_results[0].outcome == outcome
    if outcome != RuleOutcome.UNKNOWN:
        assert result.rule_results[0].candidate_value == f"English {proficiency}"
        assert result.rule_results[0].evidence == f"English: {proficiency}"


@pytest.mark.parametrize(
    ("languages", "expected"),
    [
        (
            [{"language": "German", "proficiency": "C1", "evidence": "German C1"}],
            "English B2",
        ),
        (
            [{"language": "English", "proficiency": "C1", "evidence": "English C1"}],
            "English B2 or German B1",
        ),
        (
            [
                {"language": "English", "proficiency": "B1", "evidence": "English B1"},
                {"language": "English", "proficiency": "C1", "evidence": "English C1"},
            ],
            "English B2",
        ),
    ],
)
def test_cefr_comparison_does_not_infer_different_or_ambiguous_language(
    languages, expected
):
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.LANGUAGE,
        source_text=expected,
        expected_value=expected,
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization, full_name="Review Candidate", created_by=user
    )
    add_confirmed_profile(candidate=candidate, user=user, languages=languages)
    result = evaluate_candidate_constraints(
        requirements=requirements, candidate=candidate, user=user
    )
    assert result.rule_results[0].outcome == RuleOutcome.UNKNOWN


def test_shortlist_accepts_c1_for_b2_but_excludes_lower_or_unknown_levels():
    from matching.scoring import generate_shortlist

    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.LANGUAGE,
        source_text="English at B2 level or higher",
        expected_value="English at B2 level or higher",
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidates = []
    for level in ("C1", "A2", "working knowledge"):
        candidate = Candidate.objects.create(
            organization=organization, full_name=f"Language {level}", created_by=user
        )
        candidates.append(candidate)
        add_confirmed_profile(
            candidate=candidate,
            user=user,
            languages=[
                {
                    "language": "English",
                    "proficiency": level,
                    "evidence": f"English {level}",
                }
            ],
        )
        associate_candidate_with_vacancy(
            candidate=candidate, vacancy=vacancy, user=user
        )

    run = generate_shortlist(requirements=requirements, user=user)

    assert list(run.entries.values_list("candidate_id", flat=True)) == [
        candidates[0].pk
    ]


def add_location_rule(
    *,
    requirements: VacancyRequirements,
    user: User,
    position: int = 1,
    expected_value: str = "Prishtina",
) -> HardConstraintRule:
    return create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.LOCATION,
        source_text="Candidate must be based in Prishtina.",
        expected_value=expected_value,
        position=position,
    )


def test_matching_skill_and_location_produce_inspectable_passes() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_required_skill_rule(requirements=requirements, user=user, position=1)
    add_location_rule(requirements=requirements, user=user, position=2)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic Match",
        location="  PRISHTINA ",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="python",
        evidence="Built a synthetic Django API.",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.PASSED
    assert [rule.outcome for rule in result.rule_results] == [
        RuleOutcome.PASSED,
        RuleOutcome.PASSED,
    ]
    assert result.rule_results[0].expected_value == "Python"
    assert result.rule_results[0].source_text == "Python is mandatory."
    assert result.rule_results[0].evidence == "Built a synthetic Django API."
    assert result.rule_results[1].candidate_value == "PRISHTINA"


def test_missing_skill_is_unknown_and_kept_for_review() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_required_skill_rule(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Unknown Skill Candidate",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.REVIEW
    assert result.is_eligible is True
    assert result.rule_results[0].outcome == RuleOutcome.UNKNOWN
    assert "Absence is not evidence" in result.rule_results[0].explanation


def test_known_location_mismatch_is_an_explicit_failure() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_location_rule(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Different Location",
        location="Peja",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.FAILED
    assert result.is_eligible is False
    assert result.rule_results[0].outcome == RuleOutcome.FAILED
    assert result.rule_results[0].candidate_value == "Peja"


def test_city_only_location_matches_city_and_country_requirement() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_location_rule(
        requirements=requirements,
        user=user,
        expected_value="Prishtina, Kosovo",
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="City-only Location",
        location="Prishtina",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.PASSED
    assert result.rule_results[0].outcome == RuleOutcome.PASSED
    assert result.rule_results[0].expected_value == "Prishtina, Kosovo"
    assert result.rule_results[0].candidate_value == "Prishtina"


@pytest.mark.parametrize(
    "candidate_location",
    ["Prishtina e Re", "Prishtina, Albania"],
)
def test_location_hierarchy_does_not_allow_unsafe_partial_matches(
    candidate_location: str,
) -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_location_rule(
        requirements=requirements,
        user=user,
        expected_value="Prishtina, Kosovo",
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Different Location",
        location=candidate_location,
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.FAILED
    assert result.rule_results[0].outcome == RuleOutcome.FAILED


def test_missing_location_remains_unknown() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_location_rule(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="No Location",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.REVIEW
    assert result.rule_results[0].outcome == RuleOutcome.UNKNOWN


@pytest.mark.parametrize(
    "years",
    [Decimal("5.0"), Decimal("8.5")],
)
def test_recorded_skill_years_can_prove_minimum_experience(
    years: Decimal,
) -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.MINIMUM_EXPERIENCE,
        source_text="At least five years of experience.",
        numeric_value=Decimal("5.0"),
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Experienced Candidate",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Python",
        years_experience=years,
        evidence="Synthetic employment history.",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.PASSED
    assert result.rule_results[0].candidate_value == (
        f"{format(years.normalize(), 'f')} years with Python"
    )


def test_lower_partial_experience_is_unknown_not_failure() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=HardConstraintRule.RuleType.MINIMUM_EXPERIENCE,
        source_text="At least five years of experience.",
        numeric_value=Decimal("5.0"),
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Partial Evidence",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Python",
        years_experience=Decimal("3.0"),
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.REVIEW
    assert result.rule_results[0].outcome == RuleOutcome.UNKNOWN
    assert "cannot prove" in result.rule_results[0].explanation


@pytest.mark.parametrize(
    ("rule_type", "expected_value"),
    [
        (HardConstraintRule.RuleType.WORK_MODE, "remote"),
        (HardConstraintRule.RuleType.LANGUAGE, "English B2"),
        (HardConstraintRule.RuleType.EDUCATION, "Computer science degree"),
        (HardConstraintRule.RuleType.CERTIFICATION, "AWS Developer"),
        (HardConstraintRule.RuleType.EMPLOYMENT_TYPE, "full_time"),
    ],
)
def test_unavailable_candidate_profile_facts_remain_unknown(
    rule_type: str,
    expected_value: str,
) -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    create_hard_constraint_rule(
        requirements=requirements,
        user=user,
        rule_type=rule_type,
        source_text=f"Explicit requirement: {expected_value}",
        expected_value=expected_value,
        position=1,
    )
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Unprofiled Candidate",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.REVIEW
    assert result.rule_results[0].outcome == RuleOutcome.UNKNOWN
    assert "remains eligible" in result.rule_results[0].explanation


def test_failure_overrides_unknown_in_candidate_outcome() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    add_required_skill_rule(requirements=requirements, user=user, position=1)
    add_location_rule(requirements=requirements, user=user, position=2)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Mixed Outcome",
        location="Peja",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert [rule.outcome for rule in result.rule_results] == [
        RuleOutcome.UNKNOWN,
        RuleOutcome.FAILED,
    ]
    assert result.outcome == FilterOutcome.FAILED


def test_no_explicit_rules_passes_filter_stage_without_inventing_rules() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="No Rule Candidate",
    )

    result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )

    assert result.outcome == FilterOutcome.PASSED
    assert result.rule_results == ()


def test_filter_report_evaluates_only_active_candidates_and_summarizes() -> None:
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    add_location_rule(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    Candidate.objects.create(
        organization=organization,
        full_name="Pass",
        location="Prishtina",
    )
    Candidate.objects.create(
        organization=organization,
        full_name="Review",
    )
    Candidate.objects.create(
        organization=organization,
        full_name="Fail",
        location="Peja",
    )
    Candidate.objects.create(
        organization=organization,
        full_name="Inactive",
        location="Prishtina",
        status=Candidate.Status.INACTIVE,
    )
    associate_organization_candidates_with_vacancy(vacancy=vacancy, user=user)
    Candidate.objects.create(
        organization=organization,
        full_name="Pool Only",
        location="Prishtina",
    )

    report = filter_candidates(requirements=requirements, user=user)

    assert report.evaluated_count == 3
    assert report.passed_count == 1
    assert report.review_count == 1
    assert report.failed_count == 1
    assert report.eligible_count == 2
    assert [result.candidate.full_name for result in report.results] == [
        "Fail",
        "Pass",
        "Review",
    ]


def test_filtering_repeats_permissions_and_tenant_boundary() -> None:
    owner, organization = make_workspace(username="owner")
    outsider, other = make_workspace(username="outsider")
    _, requirements = make_requirements(organization=organization, user=owner)
    confirm_requirements_draft(requirements=requirements, user=owner)
    other_candidate = Candidate.objects.create(
        organization=other,
        full_name="Other Candidate",
    )

    with pytest.raises(PermissionDenied):
        filter_candidates(requirements=requirements, user=outsider)
    with pytest.raises(PermissionDenied):
        evaluate_candidate_constraints(
            requirements=requirements,
            candidate=other_candidate,
            user=owner,
        )


def test_draft_requirements_cannot_be_evaluated() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)

    with pytest.raises(ValidationError, match="confirmed requirements"):
        filter_candidates(requirements=requirements, user=user)


def test_inactive_candidate_cannot_be_evaluated_directly() -> None:
    user, organization = make_workspace()
    _, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Inactive Candidate",
        status=Candidate.Status.INACTIVE,
    )

    with pytest.raises(ValidationError, match="active candidates"):
        evaluate_candidate_constraints(
            requirements=requirements,
            candidate=candidate,
            user=user,
        )


def test_deleted_vacancy_cannot_be_evaluated_directly() -> None:
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Candidate",
    )
    vacancy.deleted_at = vacancy.created_at
    vacancy.deleted_by = user
    vacancy.status = Vacancy.Status.CLOSED
    vacancy.save()

    with pytest.raises(ValidationError, match="Deleted vacancies"):
        evaluate_candidate_constraints(
            requirements=requirements,
            candidate=candidate,
            user=user,
        )


def test_filter_page_requires_login_and_hides_other_organizations(client) -> None:
    user, organization = make_workspace()
    other_user, other = make_workspace(username="other")
    visible, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    hidden, hidden_requirements = make_requirements(
        organization=other,
        user=other_user,
    )
    confirm_requirements_draft(requirements=hidden_requirements, user=other_user)
    visible_url = reverse(
        "matching:candidate-filter-report",
        args=[organization.slug, visible.pk],
    )

    anonymous_response = client.get(visible_url)
    client.force_login(user)
    hidden_response = client.get(
        reverse(
            "matching:candidate-filter-report",
            args=[other.slug, hidden.pk],
        )
    )

    assert anonymous_response.status_code == 302
    assert hidden_response.status_code == 404


def test_filter_page_shows_version_summary_results_and_evidence(client) -> None:
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    add_required_skill_rule(requirements=requirements, user=user, position=1)
    add_location_rule(requirements=requirements, user=user, position=2)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Visible Candidate",
        email="private@example.test",
        location="Prishtina",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Python",
        evidence="Inspectable synthetic evidence.",
    )
    add_confirmed_profile(candidate=candidate, user=user)
    associate_candidate_with_vacancy(
        candidate=candidate,
        vacancy=vacancy,
        user=user,
    )
    client.force_login(user)

    response = client.get(
        reverse(
            "matching:candidate-filter-report",
            args=[organization.slug, vacancy.pk],
        )
    )
    content = response.content.decode()

    assert response.status_code == 200
    assert "confirmed requirements version 1" in content
    assert "Visible Candidate" in content
    assert "Inspectable synthetic evidence." in content
    assert "Candidate record location" in content
    assert "private@example.test" not in content
    assert "1 confirmed candidate is ready" in content
    assert "Eligibility check" in content
    assert "No eligibility rules are active" not in content
    assert "Ready for shortlist" in content


def test_filter_page_explains_no_rule_result_before_compact_summary(client) -> None:
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="No Rule Candidate",
    )
    associate_candidate_with_vacancy(
        candidate=candidate,
        vacancy=vacancy,
        user=user,
    )
    client.force_login(user)

    response = client.get(
        reverse(
            "matching:candidate-filter-report",
            args=[organization.slug, vacancy.pk],
        )
    )
    content = response.content.decode()

    assert response.status_code == 200
    assert (
        "No eligibility rules are active; confirmed profiles continue to skill "
        "ranking." in content
    )
    assert "Review eligibility rules" in content
    vacancy_detail_url = reverse(
        "vacancies:vacancy-detail",
        args=[organization.slug, vacancy.pk],
    )
    assert f'href="{vacancy_detail_url}#confirmed-rules-title"' in content
    assert content.index("No eligibility rules are active") < content.index(
        'class="filter-summary"'
    )
    assert "Ready for shortlist" in content
    assert "Profile not confirmed" in content
    assert "No eligibility rules were applied to this candidate." in content
    assert "Deterministic filtering" not in content
    assert "hard-constraint results" not in content


def test_filter_page_without_confirmed_requirements_is_safe(client) -> None:
    user, organization = make_workspace()
    vacancy, _ = make_requirements(organization=organization, user=user)
    client.force_login(user)

    response = client.get(
        reverse(
            "matching:candidate-filter-report",
            args=[organization.slug, vacancy.pk],
        )
    )

    assert response.status_code == 200
    assert "No confirmed requirements" in response.content.decode()


def test_vacancy_detail_links_to_filter_only_after_confirmation_and_opening(
    client,
) -> None:
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    client.force_login(user)
    detail_url = reverse(
        "vacancies:vacancy-detail",
        args=[organization.slug, vacancy.pk],
    )

    draft_response = client.get(detail_url)
    confirm_requirements_and_open_vacancy(requirements=requirements, user=user)
    confirmed_response = client.get(detail_url)

    assert "Best candidates for this vacancy" not in draft_response.content.decode()
    confirmed_content = confirmed_response.content.decode()
    assert "Candidates to review" in confirmed_content
    assert "Evaluate candidates" not in confirmed_content
    assert "Direct employer" in confirmed_content
    assert 'class="status-pill status-open"' in confirmed_content
    requirements_position = confirmed_content.index("Current confirmed requirements")
    correction_position = confirmed_content.index("Create correction draft")
    assert requirements_position < correction_position
    assert confirmed_content.index("Requirements history") < confirmed_content.index(
        "Delete vacancy"
    )


def test_eligibility_focus_selects_target_page_and_ignores_unknown_id(
    client,
):
    user, organization = make_workspace()
    vacancy, requirements = make_requirements(organization=organization, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)
    for index in range(26):
        candidate = Candidate.objects.create(
            organization=organization,
            full_name=f"Candidate {index:02d}",
            created_by=user,
        )
        associate_candidate_with_vacancy(
            candidate=candidate, vacancy=vacancy, user=user
        )
    report = filter_candidates(requirements=requirements, user=user)
    target = report.results[-1].candidate
    client.force_login(user)
    url = reverse(
        "matching:candidate-filter-report", args=[organization.slug, vacancy.pk]
    )
    response = client.get(url, {"candidate": target.pk})
    assert response.context["page"].number == 2
    assert response.context["focus_candidate_id"] == target.pk
    assert (
        f'id="candidate-{target.pk}" tabindex="-1" data-eligibility-focus'
        in response.content.decode()
    )
    response = client.get(url, {"candidate": "999999999999999999999999"})
    assert response.context["focus_candidate_id"] is None
    assert "data-eligibility-focus" not in response.content.decode()
