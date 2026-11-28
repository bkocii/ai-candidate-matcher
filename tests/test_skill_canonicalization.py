from decimal import Decimal

import pytest
from django.utils import timezone

from accounts.models import OrganizationMembership, User
from candidates.models import Candidate, CandidateDocument, CandidateProfile
from matching.evaluation import (
    FilterOutcome,
    RuleOutcome,
    evaluate_candidate_constraints,
)
from matching.models import (
    CandidateSkill,
    HardConstraintRule,
    RequirementSkill,
    Skill,
)
from matching.scoring import generate_shortlist as generate_shortlist_service
from matching.scoring_policy import ALGORITHM_VERSION
from matching.services import assign_candidate_skill, sync_requirement_skills
from matching.skill_taxonomy import canonicalize_skill
from organizations.models import Organization
from tests.vacancy_candidate_helpers import (
    associate_organization_candidates_with_vacancy,
)
from vacancies.models import Vacancy, VacancyRequirements
from vacancies.services import confirm_requirements_draft

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "label",
    [
        "Hotel reception experience",
        "Hotel front-desk experience",
        "Hotel front desk experience",
        "Hotel receptionist",
    ],
)
def test_hotel_reception_wording_has_one_canonical_identity(label):
    assert canonicalize_skill(label) == canonicalize_skill("Hotel reception")


@pytest.mark.parametrize(
    "label",
    [
        "Medical reception",
        "Retail customer service",
        "Reception",
        "Front desk",
    ],
)
def test_other_reception_work_is_not_automatically_hotel_experience(label):
    assert canonicalize_skill(label).key != canonicalize_skill("Hotel reception").key


@pytest.mark.parametrize("legacy", [False, True])
def test_hotel_reception_synonyms_match_without_duplicate_score_weight(legacy):
    user, organization = make_workspace()
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["hotel reception experience", "hotel front-desk experience"],
    )
    if legacy:
        for position, label in enumerate(requirements.must_have_skills, start=1):
            skill = Skill.objects.create(
                organization=organization, name=label, created_by=user
            )
            RequirementSkill.objects.create(
                requirements=requirements,
                skill=skill,
                source_label=label,
                importance=RequirementSkill.Importance.MUST_HAVE,
                position=position,
            )
        VacancyRequirements.objects.filter(pk=requirements.pk).update(
            status=VacancyRequirements.Status.CONFIRMED,
            confirmed_by=user,
            confirmed_at=timezone.now(),
        )
        requirements.refresh_from_db()
    else:
        sync_requirement_skills(requirements=requirements, user=user)
        confirm_requirements_draft(requirements=requirements, user=user)
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Hotel Reception Candidate",
        created_by=user,
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Hotel reception",
        evidence="Hotel reception; reservations; check-in and check-out.",
    )

    run = generate_shortlist(requirements=requirements, user=user)

    entry = run.entries.get(candidate=candidate)
    assert entry.score == Decimal("100.00")
    assert len(entry.score_breakdown) == 1
    if legacy:
        assert requirements.skill_records.count() == 2


def make_workspace() -> tuple[User, Organization]:
    user = User.objects.create_user(username="canonical-recruiter")
    organization = Organization.objects.create(
        name="Canonical Skill Test",
        slug="canonical-skill-test",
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
    must_have: list[str],
) -> VacancyRequirements:
    vacancy = Vacancy.objects.create(
        organization=organization,
        title="Synthetic Backend Developer",
        description="Synthetic vacancy description.",
        created_by=user,
    )
    return VacancyRequirements.objects.create(
        vacancy=vacancy,
        version=1,
        source_description=vacancy.description,
        must_have_skills=must_have,
        created_by=user,
    )


def generate_shortlist(*, requirements: VacancyRequirements, user: User):
    associate_organization_candidates_with_vacancy(
        vacancy=requirements.vacancy,
        user=user,
    )
    for candidate in Candidate.objects.filter(organization=requirements.organization):
        if candidate.current_profile is not None:
            continue
        document = CandidateDocument.objects.create(
            candidate=candidate,
            document_type=CandidateDocument.DocumentType.CV,
            original_filename=f"candidate-{candidate.pk}.pdf",
            file=f"candidate_documents/candidate-{candidate.pk}.pdf",
            content_type="application/pdf",
            size_bytes=24,
            sha256=f"{candidate.pk:064x}",
            extraction_status=CandidateDocument.ExtractionStatus.SUCCEEDED,
            extracted_text="Synthetic confirmed CV.",
            extracted_at=timezone.now(),
            uploaded_by=user,
        )
        CandidateProfile.objects.create(
            candidate=candidate,
            source_document=document,
            version=1,
            status=CandidateProfile.Status.CONFIRMED,
            source_document_sha256=document.sha256,
            source_text_sha256=f"{candidate.pk + 1000:064x}",
            confirmed_by=user,
            confirmed_at=timezone.now(),
            created_by=user,
        )
    return generate_shortlist_service(requirements=requirements, user=user)


@pytest.mark.parametrize(
    ("source_label", "expected_key", "expected_display"),
    [
        ("Python", "python", "Python"),
        (" PYTHON   DEVELOPMENT ", "python", "Python"),
        ("Python-development", "python", "Python"),
        ("Python developer", "python", "Python"),
        ("Professional Python development experience", "python", "Python"),
        ("Django development", "django", "Django"),
        ("pytest", "automated testing", "Automated testing"),
        ("automated test suites", "automated testing", "Automated testing"),
        ("test automation", "automated testing", "Automated testing"),
        ("manual testing", "manual testing", "manual testing"),
        ("Java", "java", "Java"),
        ("JavaScript", "javascript", "JavaScript"),
    ],
)
def test_controlled_skill_canonicalization_is_explicit_and_conservative(
    source_label: str,
    expected_key: str,
    expected_display: str,
) -> None:
    canonical = canonicalize_skill(source_label)

    assert canonical.key == expected_key
    assert canonical.display_name == expected_display


def test_requirement_sync_preserves_source_wording_and_canonical_identity() -> None:
    user, organization = make_workspace()
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Python development", "Django developer"],
    )
    requirements.nice_to_have_skills = ["Python"]
    requirements.save()

    records = sync_requirement_skills(requirements=requirements, user=user)

    assert [(record.source_label, record.skill.name) for record in records] == [
        ("Python development", "Python"),
        ("Django developer", "Django"),
    ]
    assert requirements.must_have_skills == [
        "Python development",
        "Django developer",
    ]


def test_new_candidate_and_requirement_aliases_share_one_skill_identity() -> None:
    user, organization = make_workspace()
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic Python Candidate",
    )
    candidate_skill, _ = assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Python",
        evidence="Synthetic source explicitly states Python.",
    )
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Professional Python development experience"],
    )
    requirement_skill = sync_requirement_skills(
        requirements=requirements,
        user=user,
    )[0]

    assert candidate_skill.skill == requirement_skill.skill
    assert requirement_skill.skill.name == "Python"
    assert (
        requirement_skill.source_label == "Professional Python development experience"
    )


def test_existing_saved_aliases_match_for_hard_filter_and_shortlist() -> None:
    user, organization = make_workspace()
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic Existing Python Candidate",
    )
    candidate_python = Skill.objects.create(
        organization=organization,
        name="Python",
        created_by=user,
    )
    CandidateSkill.objects.create(
        candidate=candidate,
        skill=candidate_python,
        source_label="Python",
        evidence="Synthetic CV states Python.",
        years_experience=Decimal("4.0"),
        created_by=user,
    )
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Professional Python development experience"],
    )
    legacy_requirement_skill = Skill.objects.create(
        organization=organization,
        name="Professional Python development experience",
        created_by=user,
    )
    RequirementSkill.objects.create(
        requirements=requirements,
        skill=legacy_requirement_skill,
        importance=RequirementSkill.Importance.MUST_HAVE,
        source_label="Professional Python development experience",
        position=1,
    )
    HardConstraintRule.objects.create(
        requirements=requirements,
        rule_type=HardConstraintRule.RuleType.REQUIRED_SKILL,
        operator=HardConstraintRule.Operator.HAS_SKILL,
        source_text="Professional Python development is required.",
        skill=legacy_requirement_skill,
        position=1,
        created_by=user,
    )
    VacancyRequirements.objects.filter(pk=requirements.pk).update(
        status=VacancyRequirements.Status.CONFIRMED,
        confirmed_by=user,
        confirmed_at=timezone.now(),
    )
    requirements.refresh_from_db()

    filter_result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )
    run = generate_shortlist(requirements=requirements, user=user)
    entry = run.entries.get()

    assert filter_result.outcome == FilterOutcome.PASSED
    assert filter_result.rule_results[0].outcome == RuleOutcome.PASSED
    assert filter_result.rule_results[0].candidate_value == "Python"
    assert entry.score == Decimal("100.00")
    assert entry.matched_must_have == 1
    assert (
        entry.score_breakdown[0]["skill_label"]
        == "Professional Python development experience"
    )
    assert entry.score_breakdown[0]["candidate_label"] == "Python"
    assert run.algorithm_version == ALGORITHM_VERSION
    assert ALGORITHM_VERSION == "deterministic_skill_relevance.v8"


def test_existing_pytest_skill_matches_automated_testing_with_source_evidence() -> None:
    user, organization = make_workspace()
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic Test Engineer",
    )
    pytest_skill = Skill.objects.create(
        organization=organization,
        name="pytest",
        created_by=user,
    )
    CandidateSkill.objects.create(
        candidate=candidate,
        skill=pytest_skill,
        source_label="pytest",
        evidence="Built automated test suites with pytest.",
        created_by=user,
    )
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Automated testing"],
    )
    sync_requirement_skills(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)

    run = generate_shortlist(requirements=requirements, user=user)
    entry = run.entries.get()

    assert entry.score == Decimal("100.00")
    assert entry.matched_must_have == 1
    assert entry.score_breakdown[0]["candidate_label"] == "pytest"
    assert (
        entry.score_breakdown[0]["evidence"]
        == "Built automated test suites with pytest."
    )
    assert run.algorithm_version == "deterministic_skill_relevance.v8"


@pytest.mark.parametrize("unsafe_label", ["manual testing", "test management"])
def test_unsafe_testing_near_matches_score_zero(unsafe_label: str) -> None:
    user, organization = make_workspace()
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic Testing Candidate",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label=unsafe_label,
        evidence=f"Synthetic CV states {unsafe_label}.",
    )
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Automated testing"],
    )
    sync_requirement_skills(requirements=requirements, user=user)
    confirm_requirements_draft(requirements=requirements, user=user)

    entry = generate_shortlist(requirements=requirements, user=user).entries.get()

    assert entry.score == Decimal("0.00")
    assert entry.matched_must_have == 0


def test_unsafe_near_match_remains_unknown_and_is_not_shortlisted() -> None:
    user, organization = make_workspace()
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Synthetic JavaScript Candidate",
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="JavaScript",
        evidence="Synthetic CV states JavaScript.",
    )
    requirements = make_requirements(
        organization=organization,
        user=user,
        must_have=["Java"],
    )
    sync_requirement_skills(requirements=requirements, user=user)
    rule_skill = requirements.skill_records.get().skill
    HardConstraintRule.objects.create(
        requirements=requirements,
        rule_type=HardConstraintRule.RuleType.REQUIRED_SKILL,
        operator=HardConstraintRule.Operator.HAS_SKILL,
        source_text="Java is required.",
        skill=rule_skill,
        position=1,
        created_by=user,
    )
    confirm_requirements_draft(requirements=requirements, user=user)

    filter_result = evaluate_candidate_constraints(
        requirements=requirements,
        candidate=candidate,
        user=user,
    )
    run = generate_shortlist(requirements=requirements, user=user)

    assert filter_result.outcome == FilterOutcome.REVIEW
    assert filter_result.rule_results[0].outcome == RuleOutcome.UNKNOWN
    assert run.eligible_count == 0
    assert run.entries.count() == 0
