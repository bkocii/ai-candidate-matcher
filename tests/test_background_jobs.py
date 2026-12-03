from datetime import timedelta

import pytest
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from ai_gateway import AIGatewayUnavailableError
from ai_gateway.testing import FakeAIGateway
from candidates.models import Candidate, CandidateDocument, CandidateProfile
from matching.scoring import generate_shortlist
from matching.services import assign_candidate_skill
from operations.models import BackgroundJob, BackgroundTask
from operations.services import (
    process_next_background_task,
    queue_candidate_profile_batch,
    queue_shortlist_assessment_batch,
    retry_background_job,
)
from tests.test_candidate_ai_extraction import (
    extracted_output,
)
from tests.test_candidate_ai_extraction import (
    make_workspace as make_profile_workspace,
)
from tests.test_candidate_ai_extraction import (
    metadata as profile_metadata,
)
from tests.test_match_ai_assessment import (
    ConfiguredAssessmentGateway,
)
from tests.test_match_ai_assessment import (
    make_workspace as make_match_workspace,
)
from tests.vacancy_candidate_helpers import associate_candidate_with_vacancy

pytestmark = pytest.mark.django_db


def profile_gateway():
    return FakeAIGateway(
        response=extracted_output(),
        metadata=profile_metadata(),
    )


@pytest.mark.parametrize(
    ("evidence", "code", "message"),
    [
        (
            "Django statement absent from source",
            "profile_evidence:source:skill:1",
            "quoted evidence was not found in the source CV",
        ),
        (
            "Python: 5 years",
            "profile_evidence:fact:skill:1",
            "claimed fact was not supported by its quoted evidence",
        ),
    ],
)
def test_profile_evidence_failure_is_actionable_and_retry_can_recover(
    client, evidence, code, message
):
    user, organization, _, document = make_profile_workspace()
    job = queue_candidate_profile_batch(organization=organization, user=user).job
    output = extracted_output()
    skills = list(output.skills)
    skills = [skills[1].model_copy(update={"evidence": evidence})]
    gateway = FakeAIGateway(
        response=output.model_copy(update={"skills": skills}),
        metadata=profile_metadata(),
    )

    task = process_next_background_task(job_id=job.pk, gateway=gateway)

    assert task.status == BackgroundTask.Status.SKIPPED
    assert task.failure_code == code
    assert len(gateway.calls) == 2
    assert not CandidateProfile.objects.filter(source_document=document).exists()
    client.force_login(user)
    response = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )
    content = response.content.decode()
    assert "skill item 1" in content
    assert message in content
    assert "No profile was saved" in content
    assert "Download original CV" in content
    assert (
        reverse(
            "candidates:candidate-document-download",
            args=[organization.slug, document.candidate_id, document.pk],
        )
        in content
    )
    assert document.extracted_text not in content
    assert evidence not in task.failure_code

    assert retry_background_job(job=job, user=user) == 1
    task.refresh_from_db()
    assert task.failure_code == ""
    recovered = process_next_background_task(job_id=job.pk, gateway=profile_gateway())
    assert recovered.status == BackgroundTask.Status.SUCCEEDED
    assert CandidateProfile.objects.filter(source_document=document).count() == 1


def test_profile_batch_is_idempotent_and_creates_reviewable_draft():
    user, organization, _, document = make_profile_workspace()

    first = queue_candidate_profile_batch(organization=organization, user=user)
    duplicate = queue_candidate_profile_batch(organization=organization, user=user)

    assert first.created is True
    assert duplicate.created is False
    assert duplicate.job == first.job
    assert first.job.tasks.count() == 1

    gateway = profile_gateway()
    task = process_next_background_task(job_id=first.job.pk, gateway=gateway)

    profile = CandidateProfile.objects.get(source_document=document)
    first.job.refresh_from_db()
    assert task.status == BackgroundTask.Status.SUCCEEDED
    assert task.outcome == BackgroundTask.Outcome.CREATED
    assert profile.status == CandidateProfile.Status.DRAFT
    assert profile.confirmed_by is None
    assert first.job.status == BackgroundJob.Status.SUCCEEDED
    assert len(gateway.calls) == 1
    assert (
        queue_candidate_profile_batch(
            organization=organization,
            user=user,
        ).job
        == first.job
    )


def test_single_retry_keeps_other_exceptions_visible_and_cannot_cross_jobs(client):
    user, organization, _, document = make_profile_workspace()
    job = queue_candidate_profile_batch(organization=organization, user=user).job
    first = job.tasks.get()
    second = BackgroundTask.objects.create(
        job=job,
        target_type=first.target_type,
        target_id=document.pk + 1000,
        status=BackgroundTask.Status.SKIPPED,
        failure_code="application_validation",
    )
    first.status = BackgroundTask.Status.SKIPPED
    first.failure_code = "application_validation"
    first.save()
    client.force_login(user)
    response = client.post(
        reverse("operations:task-retry", args=[organization.slug, job.pk, first.pk])
    )
    assert response.status_code == 302
    first.refresh_from_db()
    second.refresh_from_db()
    job.refresh_from_db()
    assert first.status == BackgroundTask.Status.QUEUED
    assert second.status == BackgroundTask.Status.SKIPPED
    assert job.skipped_count == 1
    assert job.tasks.filter(status="queued").count() == 1
    assert (
        client.post(
            reverse(
                "operations:task-retry",
                args=[organization.slug, job.pk, second.pk + 1000],
            )
        ).status_code
        == 404
    )
    assert retry_background_job(job=job, user=user) == 1
    job.refresh_from_db()
    assert job.skipped_count == 0
    assert job.tasks.filter(status="queued").count() == 2


def test_completed_job_page_shows_processing_times_and_duration(client):
    user, organization, _, _ = make_profile_workspace()
    job = queue_candidate_profile_batch(organization=organization, user=user).job
    process_next_background_task(job_id=job.pk, gateway=profile_gateway())
    completed_at = timezone.now()
    started_at = completed_at - timedelta(seconds=65)
    BackgroundJob.objects.filter(pk=job.pk).update(
        started_at=started_at,
        completed_at=completed_at,
    )
    client.force_login(user)

    response = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )

    content = response.content.decode()
    assert response.status_code == 200
    assert "Processing times" in content
    assert "Started" in content
    assert "Completed" in content
    assert "Duration" in content
    assert "1 min 5 sec" in content
    assert content.count("UTC") >= 4


def test_assessment_job_shows_active_progress_and_vacancy_review_links(client):
    user, organization, _, _, _, vacancy, run, _ = make_match_workspace()
    job = queue_shortlist_assessment_batch(run=run, user=user).job
    client.force_login(user)
    url = reverse("operations:job-detail", args=[organization.slug, job.pk])
    response = client.get(url)
    content = response.content.decode()
    assert response.context["job_is_processing"] is True
    assert response.context["assessment_vacancy"] == vacancy
    assert 'data-job-processing="1"' in content
    assert "job-progress.js" in content
    assert f"?vacancy={vacancy.pk}&amp;scope=pending" in content
    assert "Review candidates" in content

    job.tasks.update(status=BackgroundTask.Status.RUNNING, started_at=timezone.now())
    content = client.get(url).content.decode()
    assert "Assessing this candidate" in content
    assert "Waiting for worker" not in content

    job.tasks.update(status=BackgroundTask.Status.QUEUED)
    process_next_background_task(job_id=job.pk, gateway=ConfiguredAssessmentGateway())
    response = client.get(url)
    assert response.context["job_is_processing"] is False
    assert 'data-job-processing="0"' in response.content.decode()


def test_profile_batch_reuses_profiled_source_and_queues_new_corrected_cv_only():
    user, organization, candidate, old_document = make_profile_workspace()
    old_profile = CandidateProfile.objects.create(
        candidate=candidate,
        source_document=old_document,
        version=1,
        source_document_sha256=old_document.sha256,
        source_text_sha256="b" * 64,
        ambiguities=["Recruiter review required"],
        created_by=user,
    )
    corrected = CandidateDocument.objects.create(
        candidate=candidate,
        document_type=CandidateDocument.DocumentType.CV,
        original_filename="corrected-cv.pdf",
        file="candidate_documents/corrected-cv.pdf",
        content_type="application/pdf",
        size_bytes=2_000,
        sha256="c" * 64,
        extraction_status=CandidateDocument.ExtractionStatus.SUCCEEDED,
        extracted_text=old_document.extracted_text,
        extracted_at=timezone.now(),
        uploaded_by=user,
    )

    queued = queue_candidate_profile_batch(organization=organization, user=user)

    task = queued.job.tasks.get()
    assert task.target_id == corrected.pk
    assert task.target_id != old_profile.source_document_id


def _add_skill_only_candidate(*, user, organization, vacancy):
    candidate = Candidate.objects.create(
        organization=organization,
        full_name="Second Synthetic Candidate",
        location="Prishtina",
        created_by=user,
    )
    assign_candidate_skill(
        candidate=candidate,
        user=user,
        label="Python",
        evidence="Python: five years",
        years_experience=5,
    )
    associate_candidate_with_vacancy(
        candidate=candidate,
        vacancy=vacancy,
        user=user,
    )
    document = CandidateDocument.objects.create(
        candidate=candidate,
        document_type=CandidateDocument.DocumentType.CV,
        original_filename="second-candidate.pdf",
        file="candidate_documents/second-candidate.pdf",
        content_type="application/pdf",
        size_bytes=24,
        sha256="f" * 64,
        extraction_status=CandidateDocument.ExtractionStatus.SUCCEEDED,
        extracted_text="Python: five years",
        extracted_at=timezone.now(),
        uploaded_by=user,
    )
    profile = CandidateProfile.objects.create(
        candidate=candidate,
        source_document=document,
        version=1,
        status=CandidateProfile.Status.CONFIRMED,
        source_document_sha256=document.sha256,
        source_text_sha256="e" * 64,
        skills=[
            {
                "name": "Python",
                "evidence": "Python: five years",
                "years_experience": "5.0",
            }
        ],
        confirmed_by=user,
        confirmed_at=timezone.now(),
        created_by=user,
    )
    return candidate, profile


def test_shortlist_batch_isolates_failures_and_explicit_retry_resumes_work():
    user, organization, _, _, _, _, original_run, _ = make_match_workspace()
    _, second_profile = _add_skill_only_candidate(
        user=user,
        organization=organization,
        vacancy=original_run.vacancy,
    )
    run = generate_shortlist(requirements=original_run.requirements, user=user)
    queued = queue_shortlist_assessment_batch(run=run, user=user)
    duplicate = queue_shortlist_assessment_batch(run=run, user=user)
    assert duplicate.job == queued.job
    assert duplicate.created is False
    assert queued.job.total_count == 2

    failed = process_next_background_task(
        job_id=queued.job.pk,
        gateway=FakeAIGateway(error=AIGatewayUnavailableError()),
    )
    confirmed_at = second_profile.confirmed_at
    CandidateProfile.objects.filter(pk=second_profile.pk).update(
        status=CandidateProfile.Status.DRAFT,
        confirmed_by=None,
        confirmed_at=None,
    )
    skipped = process_next_background_task(
        job_id=queued.job.pk,
        gateway=ConfiguredAssessmentGateway(),
    )

    queued.job.refresh_from_db()
    assert failed.status == BackgroundTask.Status.FAILED
    assert failed.failure_code == "ai_service_unavailable"
    assert skipped.status == BackgroundTask.Status.SKIPPED
    assert skipped.failure_code == "confirmed_profile_required"
    assert queued.job.status == BackgroundJob.Status.COMPLETED_WITH_ERRORS
    assert queued.job.failed_count == 1
    assert queued.job.skipped_count == 1

    CandidateProfile.objects.filter(pk=second_profile.pk).update(
        status=CandidateProfile.Status.CONFIRMED,
        confirmed_by=user,
        confirmed_at=confirmed_at,
    )
    assert retry_background_job(job=queued.job, user=user) == 2
    retried = process_next_background_task(
        job_id=queued.job.pk,
        gateway=ConfiguredAssessmentGateway(),
    )
    assert retried.status == BackgroundTask.Status.SUCCEEDED
    assert retried.attempt_count == 2


def test_shortlist_batch_creates_assessment_without_a_candidate_decision():
    user, _, _, _, profile, _, run, entry = make_match_workspace()
    queued = queue_shortlist_assessment_batch(run=run, user=user)

    task = process_next_background_task(
        job_id=queued.job.pk,
        gateway=ConfiguredAssessmentGateway(),
    )

    assessment = entry.assessments.get()
    queued.job.refresh_from_db()
    assert task.status == BackgroundTask.Status.SUCCEEDED
    assert task.result_id == assessment.pk
    assert assessment.candidate_profile == profile
    assert not entry.review_decisions.exists()
    assert queued.job.status == BackgroundJob.Status.SUCCEEDED


def test_expired_task_reuses_saved_profile_without_another_ai_call():
    user, organization, candidate, document = make_profile_workspace()
    queued = queue_candidate_profile_batch(organization=organization, user=user)
    profile = CandidateProfile.objects.create(
        candidate=candidate,
        source_document=document,
        version=1,
        source_document_sha256=document.sha256,
        source_text_sha256="d" * 64,
        ambiguities=["Recruiter review required"],
        created_by=user,
    )
    task = queued.job.tasks.get()
    task.status = BackgroundTask.Status.RUNNING
    task.lease_expires_at = timezone.now() - timedelta(minutes=1)
    task.save(update_fields=("status", "lease_expires_at", "updated_at"))
    gateway = FakeAIGateway(error=AssertionError("AI must not be called"))

    resumed = process_next_background_task(job_id=queued.job.pk, gateway=gateway)

    assert resumed.status == BackgroundTask.Status.SUCCEEDED
    assert resumed.outcome == BackgroundTask.Outcome.REUSED
    assert resumed.result_id == profile.pk
    assert gateway.calls == []


def test_job_routes_are_tenant_scoped_and_show_batch_controls(client):
    user, organization, _, _ = make_profile_workspace()
    other_user, other_organization, _, _ = make_profile_workspace(
        username="other-recruiter"
    )
    job = queue_candidate_profile_batch(organization=organization, user=user).job
    client.force_login(user)

    candidate_page = client.get(
        reverse("candidates:candidate-list", args=[organization.slug])
    )
    job_page = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )
    hidden = client.get(
        reverse("operations:job-detail", args=[other_organization.slug, job.pk])
    )

    assert candidate_page.status_code == 200
    assert b"Queue pending profile extraction" in candidate_page.content
    assert job_page.status_code == 200
    assert b"Profile confirmation" in job_page.content
    assert b"<span>Queued</span><strong>1</strong>" in job_page.content
    assert b"<span>Running</span><strong>0</strong>" in job_page.content
    assert b"Refresh status" in job_page.content
    assert b"Back to intake" not in job_page.content
    assert hidden.status_code == 404
    assert other_user != user

    task = job.tasks.get()
    task.status = BackgroundTask.Status.RUNNING
    task.save(update_fields=("status", "updated_at"))
    running_page = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )
    assert b"<span>Queued</span><strong>0</strong>" in running_page.content
    assert b"<span>Running</span><strong>1</strong>" in running_page.content


def test_worker_burst_reports_only_safe_task_identifiers(monkeypatch, capsys):
    user, organization, _, _ = make_profile_workspace()
    queued = queue_candidate_profile_batch(organization=organization, user=user)
    task = queued.job.tasks.get()

    def fake_process(*, job_id=None, gateway=None):
        if fake_process.called:
            return None
        fake_process.called = True
        task.status = BackgroundTask.Status.SUCCEEDED
        return task

    fake_process.called = False
    monkeypatch.setattr(
        "operations.management.commands.run_background_worker."
        "process_next_background_task",
        fake_process,
    )

    call_command("run_background_worker", "--burst", "--job", str(queued.job.pk))
    output = capsys.readouterr().out
    assert f"Processed task {task.pk}: succeeded." in output
    assert "arta@example.test" not in output
    assert "Arta Krasniqi" not in output


def test_vacancy_assessment_stays_in_place_and_updates_results(client):
    user, organization, _, _, _, vacancy, run, _ = make_match_workspace()
    client.force_login(user)
    vacancy_url = reverse(
        "vacancies:vacancy-detail", args=[organization.slug, vacancy.pk]
    )
    response = client.post(
        reverse(
            "operations:shortlist-assessment-batch-queue",
            args=[organization.slug, vacancy.pk, run.pk],
        )
    )
    assert response.url == f"{vacancy_url}#shortlist-title"
    job = BackgroundJob.objects.get(scope_id=run.pk)
    response = client.get(vacancy_url)
    content = response.content.decode()
    assert response.context["assessment_processing"] is True
    assert 'data-vacancy-assessment="1"' in content
    assert "0 of 1 completed" in content
    assert "Waiting for assessment" in content
    assert "vacancy-assessment-progress.js" in content
    assert "Processing details" in content
    assert "Assess shortlist with AI" not in content

    job.tasks.update(status=BackgroundTask.Status.RUNNING)
    assert "Assessing this candidate" in client.get(vacancy_url).content.decode()
    job.tasks.update(status=BackgroundTask.Status.QUEUED)
    process_next_background_task(job_id=job.pk, gateway=ConfiguredAssessmentGateway())
    response = client.get(vacancy_url)
    content = response.content.decode()
    assert response.context["assessment_processing"] is False
    assert 'data-vacancy-assessment="0"' in content
    assert "1 of 1 processed" in content
    assert "Review candidate" in content
    entry = response.context["latest_match_entries"][0]
    review_url = reverse(
        "matching:assessment-review-detail",
        args=[organization.slug, entry.latest_assessment.pk],
    )
    assert review_url in content
    response = client.post(
        reverse(
            "matching:assessment-review-decide",
            args=[organization.slug, entry.latest_assessment.pk],
        ),
        {"decision": "approved", "notes": ""},
    )
    assert response.url == review_url + "?decision=1#assessment-review-title"
    assert (
        "View review"
        in client.get(vacancy_url, {"candidates": "approved"}).content.decode()
    )


def test_vacancy_assessment_failure_links_to_retry_details(client):
    user, organization, _, _, _, vacancy, run, _ = make_match_workspace()
    job = queue_shortlist_assessment_batch(run=run, user=user).job
    job.tasks.update(status=BackgroundTask.Status.FAILED)
    client.force_login(user)
    response = client.get(
        reverse("vacancies:vacancy-detail", args=[organization.slug, vacancy.pk])
    )
    assert response.context["assessment_processing"] is False
    assert response.context["assessment_exceptions"] == 1
    assert "Assessment needs attention" in response.content.decode()
    assert "Processing details and retries" in response.content.decode()
