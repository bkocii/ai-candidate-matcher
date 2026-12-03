import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from matching.decisions import record_review_decision
from matching.scoring import generate_shortlist
from operations.models import BackgroundJob, BackgroundTask
from operations.services import process_next_background_task, retry_background_job
from outreach.models import OutreachDraft, OutreachDraftAction, OutreachDraftApproval
from outreach.preparation import queue_vacancy_emails, vacancy_email_rows
from tests.test_background_jobs import _add_skill_only_candidate
from tests.test_outreach_drafts import ConfiguredOutreachGateway, approved_workspace
from tests.test_outreach_workflow import add_permitted_source
from tests.test_recruiter_review import create_assessment

pytestmark = pytest.mark.django_db


def workspace():
    values = approved_workspace()
    user, organization, candidate, _, _, vacancy, run, _, _, first = values
    add_permitted_source(candidate=candidate, user=user)
    second_candidate, profile = _add_skill_only_candidate(
        user=user, organization=organization, vacancy=vacancy
    )
    second_candidate.email = "second@example.test"
    second_candidate.save()
    add_permitted_source(candidate=second_candidate, user=user)
    current_run = generate_shortlist(requirements=run.requirements, user=user)
    assessment = create_assessment(
        user, profile, current_run.entries.get(candidate=second_candidate)
    )
    second = record_review_decision(
        assessment=assessment,
        user=user,
        decision="rejected",
        notes="Internal recruiter note must not appear in email",
    )
    return user, organization, vacancy, candidate, second_candidate, first, second


def test_prepare_selected_emails_in_background_and_reuse_existing_drafts(client):
    user, organization, vacancy, _, _, first, second = workspace()
    client.force_login(user)
    url = reverse("outreach:vacancy-emails", args=[organization.slug, vacancy.pk])
    response = client.get(url, {"decision": first.pk})
    assert response.status_code == 200
    assert response.context["form"]["decisions"].value() == [str(first.pk)]
    assert len(response.context["email_rows"]) == 2
    response = client.post(
        url,
        {
            "decisions": [first.pk, second.pk],
            "candidate_facing_guidance": "We will contact you next week.",
        },
    )
    assert response.url == url
    job = BackgroundJob.objects.get(workflow="vacancy_email_batch")
    assert job.total_count == 2
    assert not OutreachDraft.objects.exists()
    assert client.get(url).context["email_processing"]
    for _ in range(2):
        gateway = ConfiguredOutreachGateway()
        task = process_next_background_task(job_id=job.pk, gateway=gateway)
        assert task.status == BackgroundTask.Status.SUCCEEDED
        assert "We will contact you next week." in gateway.calls[0].prompt
        assert first.notes not in gateway.calls[0].prompt
        assert second.notes not in gateway.calls[0].prompt
    response = client.get(url)
    assert not response.context["email_processing"]
    assert OutreachDraft.objects.count() == 2
    assert not OutreachDraftApproval.objects.exists()
    assert not OutreachDraftAction.objects.exists()
    assert all(row["status"] == "Draft" for row in response.context["email_rows"])
    assert "Review email" in response.content.decode()
    with pytest.raises(ValidationError):
        queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk])
    assert OutreachDraft.objects.count() == 2
    assert BackgroundJob.objects.filter(workflow="vacancy_email_batch").count() == 1
    job_page = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )
    assert "Review prepared emails" in job_page.content.decode()
    assert "Inspect email draft" in job_page.content.decode()


def test_worker_rechecks_withdrawn_contact_and_supports_retry():
    user, _, vacancy, candidate, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job
    source = candidate.sources.last()
    source.contact_permission = "withdrawn"
    source.save()
    result = process_next_background_task(
        job_id=job.pk, gateway=ConfiguredOutreachGateway()
    )
    assert result.status == BackgroundTask.Status.SKIPPED
    assert not OutreachDraft.objects.exists()
    source.contact_permission = "permitted"
    source.save()
    retry_background_job(job=job, user=user)
    result = process_next_background_task(
        job_id=job.pk, gateway=ConfiguredOutreachGateway()
    )
    assert result.status == BackgroundTask.Status.SUCCEEDED


def test_cross_tenant_selection_and_changed_decisions_create_no_jobs(client):
    user, organization, vacancy, candidate, _, first, _ = workspace()
    other_values = approved_workspace(username="other-email-org")
    other_decision = other_values[-1]
    client.force_login(user)
    url = reverse("outreach:vacancy-emails", args=[organization.slug, vacancy.pk])
    response = client.post(url, {"decisions": [first.pk, other_decision.pk]})
    assert response.context["form"].errors
    assert not BackgroundJob.objects.filter(workflow="vacancy_email_batch").exists()
    candidate.location = "Peja"
    candidate.save()
    with pytest.raises(ValidationError):
        queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk])
    foreign_url = reverse(
        "outreach:vacancy-emails", args=[organization.slug, other_values[5].pk]
    )
    assert client.get(foreign_url).status_code == 404


def test_new_decision_after_queue_does_not_generate_old_decision_email():
    user, _, vacancy, _, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job
    record_review_decision(
        assessment=first.assessment,
        user=user,
        decision="revisit",
        notes="Need clarification",
    )
    task = process_next_background_task(
        job_id=job.pk, gateway=ConfiguredOutreachGateway()
    )
    assert task.status == BackgroundTask.Status.SKIPPED
    assert not OutreachDraft.objects.exists()


def test_previous_decision_email_remains_visible_when_new_message_is_possible():
    user, _, vacancy, _, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job
    process_next_background_task(job_id=job.pk, gateway=ConfiguredOutreachGateway())
    record_review_decision(
        assessment=first.assessment,
        user=user,
        decision="revisit",
        notes="Clarify dates",
    )
    row = next(
        row
        for row in vacancy_email_rows(vacancy=vacancy, user=user)
        if row["candidate"].pk == first.shortlist_entry.candidate_id
    )
    assert row["can_prepare"]
    assert row["draft"] is None
    assert row["previous_draft"] is not None


def test_email_target_permission_failure_is_not_reported_as_revoked_membership(
    client, monkeypatch
):
    from django.core.exceptions import PermissionDenied

    import outreach.preparation

    user, organization, vacancy, _, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job

    def denied(*args, **kwargs):
        raise PermissionDenied("Target cannot be verified")

    monkeypatch.setattr(outreach.preparation, "process_email_preparation_task", denied)
    task = process_next_background_task(job_id=job.pk)
    assert task.failure_code == "target_authorization_failed"
    client.force_login(user)
    response = client.get(
        reverse("operations:job-detail", args=[organization.slug, job.pk])
    )
    assert "recruiter access is currently active" in response.content.decode()
    assert "Recruiter access is no longer active" not in response.content.decode()


def test_email_worker_still_refuses_revoked_membership():
    from accounts.models import OrganizationMembership

    user, organization, vacancy, _, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job
    OrganizationMembership.objects.filter(user=user, organization=organization).update(
        is_active=False
    )
    task = process_next_background_task(
        job_id=job.pk, gateway=ConfiguredOutreachGateway()
    )
    assert task.failure_code == "authorization_failed"
    assert not OutreachDraft.objects.exists()


def test_ineligible_candidate_email_moves_to_history_and_cannot_be_used(client):
    from outreach.workflow import (
        approve_outreach_draft,
        assess_manual_action_eligibility,
        record_outreach_draft_action,
    )
    from tests.test_matching_filtering import add_location_rule
    from vacancies.services import (
        confirm_requirements_draft,
        create_next_requirements_draft,
    )

    user, organization, vacancy, candidate, _, first, _ = workspace()
    job = queue_vacancy_emails(vacancy=vacancy, user=user, decision_ids=[first.pk]).job
    process_next_background_task(job_id=job.pk, gateway=ConfiguredOutreachGateway())
    draft = OutreachDraft.objects.get(review_decision=first)
    approve_outreach_draft(
        draft=draft,
        user=user,
        notes="Checked exact email",
        contact_permission_confirmed=True,
    )
    requirements, _ = create_next_requirements_draft(vacancy=vacancy, user=user)
    add_location_rule(requirements=requirements, user=user, expected_value="Peja")
    confirm_requirements_draft(requirements=requirements, user=user)
    vacancy.refresh_from_db()
    assert all(
        row["candidate"].pk != candidate.pk
        for row in vacancy_email_rows(vacancy=vacancy, user=user)
    )
    client.force_login(user)
    response = client.get(
        reverse("outreach:vacancy-emails", args=[organization.slug, vacancy.pk])
    )
    assert all(
        row["candidate"].pk != candidate.pk for row in response.context["email_rows"]
    )
    assert response.context["historical_email_rows"][0]["draft"] == draft
    assert "View historical email" in response.content.decode()
    assert not assess_manual_action_eligibility(draft=draft, user=user).can_proceed
    with pytest.raises(ValidationError):
        record_outreach_draft_action(draft=draft, user=user, action_type="email_app")
    content = client.get(
        reverse("outreach:outreach-draft-detail", args=[organization.slug, draft.pk])
    ).content.decode()
    assert "Historical email — not available for use" in content
    assert "Exact version approved</span>" not in content
    assert not OutreachDraftAction.objects.exists()


def test_reviews_link_to_scoped_emails_and_tenant_vacancy_chooser(client):
    user, organization, vacancy, _, _, _, _ = workspace()
    other = approved_workspace(username="other-email-chooser")
    client.force_login(user)
    reviews_url = reverse("matching:assessment-review-queue", args=[organization.slug])
    chooser_url = reverse("outreach:organization-emails", args=[organization.slug])
    email_url = reverse("outreach:vacancy-emails", args=[organization.slug, vacancy.pk])
    assert chooser_url in client.get(reviews_url).content.decode()
    assert (
        email_url in client.get(reviews_url, {"vacancy": vacancy.pk}).content.decode()
    )
    chooser = client.get(chooser_url)
    assert list(chooser.context["email_vacancies"]) == [vacancy]
    foreign_email_url = reverse(
        "outreach:vacancy-emails", args=[other[1].slug, other[5].pk]
    )
    assert foreign_email_url not in chooser.content.decode()
