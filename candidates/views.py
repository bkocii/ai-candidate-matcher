import csv
from io import BytesIO
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from ai_gateway import AIGatewayError
from audit.models import AuditEvent
from audit.services import record_audit_event
from candidates.ai_extraction import (
    confirm_candidate_profile,
    extract_candidate_profile,
)
from candidates.classification_notes import classification_notes, review_ambiguities
from candidates.corrections import (
    create_corrected_profile_version,
    update_candidate_record,
    update_candidate_source,
)
from candidates.documents import (
    CandidateDocumentDeliveryError,
    CandidateDocumentUploadError,
    load_private_candidate_document,
    upload_candidate_cv,
)
from candidates.forms import (
    CandidateCSVImportForm,
    CandidateCVUploadForm,
    CandidateEditForm,
    CandidateManualEntryForm,
    CandidateProfileCorrectionForm,
    CandidateSourceEditForm,
    candidate_values_from_manual_form,
    source_values_from_import_form,
    source_values_from_manual_form,
)
from candidates.models import (
    Candidate,
    CandidateDocument,
    CandidateIntakeBatch,
    CandidateIntakeItem,
    CandidateProfile,
    CandidateSource,
    CandidateVacancyConsideration,
)
from candidates.profile_review import candidate_profile_conflicts
from candidates.reuse import add_candidates_from_pool, assess_candidate_pool_reuse
from candidates.services import (
    CSV_HEADERS,
    CandidateDeletionError,
    CandidateDuplicateFinder,
    CandidateImportFileError,
    cancel_candidate_deletion,
    create_candidate_quick_add,
    delete_candidate,
    import_candidate_csv,
    request_candidate_deletion,
)
from matching.automation import refresh_candidate_shortlists
from organizations.models import Organization
from organizations.permissions import (
    can_administer_organization,
    require_organization_admin,
)
from vacancies.models import Vacancy


def _visible_organization(request, organization_slug: str) -> Organization:
    return get_object_or_404(
        Organization.objects.visible_to(request.user),
        slug=organization_slug,
    )


@login_required
def candidate_list(request, organization_slug: str):
    organization = _visible_organization(request, organization_slug)
    candidates = (
        Candidate.objects.for_organization(organization)
        .not_deleted()
        .order_by("full_name", "id")
    )
    page = Paginator(candidates, 25).get_page(request.GET.get("page"))
    return render(
        request,
        "candidates/candidate_list.html",
        {"organization": organization, "page": page, "vacancy": None},
    )


@login_required
def vacancy_candidate_list(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = get_object_or_404(
        Vacancy.objects.for_organization(organization).active(),
        pk=vacancy_id,
    )
    candidates = (
        Candidate.objects.for_vacancy(vacancy).not_deleted().order_by("full_name", "id")
    )
    page = Paginator(candidates, 25).get_page(request.GET.get("page"))
    return render(
        request,
        "candidates/candidate_list.html",
        {"organization": organization, "page": page, "vacancy": vacancy},
    )


@login_required
def vacancy_candidate_pool_add(request, organization_slug: str, vacancy_id: int):
    organization = _visible_organization(request, organization_slug)
    vacancy = get_object_or_404(
        Vacancy.objects.for_organization(organization).active(),
        pk=vacancy_id,
    )
    if request.method == "POST":
        try:
            candidate_ids = [
                int(value) for value in request.POST.getlist("candidate_ids")
            ]
            created = add_candidates_from_pool(
                vacancy=vacancy,
                user=request.user,
                candidate_ids=candidate_ids,
            )
        except (TypeError, ValueError, ValidationError) as error:
            error_messages = getattr(error, "messages", None) or [str(error)]
            messages.error(request, "; ".join(error_messages))
            return redirect(
                "candidates:vacancy-candidate-pool-add",
                organization_slug=organization.slug,
                vacancy_id=vacancy.pk,
            )
        messages.success(
            request,
            f"Added {len(created)} candidate{'s' if len(created) != 1 else ''} "
            "from the organization pool.",
        )
        return redirect(
            "vacancies:vacancy-detail",
            organization_slug=organization.slug,
            vacancy_id=vacancy.pk,
        )

    candidates = (
        Candidate.objects.for_organization(organization)
        .not_deleted()
        .exclude(vacancy_considerations__vacancy=vacancy)
        .prefetch_related("sources", "profile_versions")
        .order_by("full_name", "id")
        .distinct()
    )
    query = request.GET.get("q", "").strip()
    if query:
        candidates = candidates.filter(
            Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(location__icontains=query)
        )
    page = Paginator(candidates, 25).get_page(request.GET.get("page"))
    rows = [
        {
            "candidate": candidate,
            "eligibility": assess_candidate_pool_reuse(
                candidate=candidate,
                vacancy=vacancy,
            ),
            "has_confirmed_profile": any(
                profile.status == CandidateProfile.Status.CONFIRMED
                for profile in candidate.profile_versions.all()
            ),
        }
        for candidate in page.object_list
    ]
    return render(
        request,
        "candidates/candidate_pool_add.html",
        {
            "organization": organization,
            "vacancy": vacancy,
            "page": page,
            "rows": rows,
            "query": query,
            "eligible_count": sum(row["eligibility"].can_add for row in rows),
        },
    )


def _candidate_navigation(request, organization, candidate):
    vacancy_id = request.POST.get("vacancy", request.GET.get("vacancy", ""))
    origin = None
    if (
        str(vacancy_id).isascii()
        and str(vacancy_id).isdigit()
        and len(str(vacancy_id)) < 12
    ):
        origin = (
            Vacancy.objects.for_organization(organization)
            .active()
            .filter(
                pk=vacancy_id,
                pk__in=CandidateVacancyConsideration.objects.filter(
                    candidate=candidate, vacancy__organization=organization
                ).values("vacancy_id"),
            )
            .first()
        )
    overview_url = reverse(
        "candidates:candidate-detail", args=[organization.slug, candidate.pk]
    )
    return {
        "origin_vacancy": origin,
        "candidate_overview_url": (
            f"{overview_url}?vacancy={origin.pk}" if origin else overview_url
        ),
        "profile_return_to": (
            reverse("vacancies:vacancy-detail", args=[organization.slug, origin.pk])
            if origin
            else ""
        ),
    }


@login_required
def candidate_detail(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    documents = candidate.documents.filter(deleted_at__isnull=True).prefetch_related(
        "profile_versions"
    )
    sources = candidate.sources.select_related("recorded_by")
    intake_batches = (
        CandidateIntakeBatch.objects.for_organization(organization)
        .filter(
            items__candidate=candidate, items__status=CandidateIntakeItem.Status.CREATED
        )
        .order_by("id")
        .distinct()
    )
    vacancy_considerations = (
        CandidateVacancyConsideration.objects.for_organization(organization)
        .filter(candidate=candidate)
        .select_related("vacancy", "vacancy__client_company", "source", "document")
    )
    latest_document = documents.filter(document_type="cv").first()
    latest_profile = (
        latest_document.profile_versions.first() if latest_document else None
    )
    profile_conflicts = (
        candidate_profile_conflicts(candidate=candidate, profile=latest_profile)
        if latest_profile is not None
        else ()
    )
    return render(
        request,
        "candidates/candidate_detail.html",
        {
            "organization": organization,
            "candidate": candidate,
            "latest_profile": latest_profile,
            "profile_review_ambiguities": review_ambiguities(latest_profile)
            if latest_profile
            else (),
            "latest_document": latest_document,
            "profile_conflicts": profile_conflicts,
            **_candidate_navigation(request, organization, candidate),
            "documents": documents,
            "sources": sources,
            "intake_batches": intake_batches,
            "vacancy_considerations": vacancy_considerations,
            "can_administer": can_administer_organization(request.user, organization),
        },
    )


@login_required
def candidate_edit(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    original_location = candidate.location
    form = CandidateEditForm(request.POST or None, instance=candidate)
    if request.method == "POST" and form.is_valid():
        matching_inputs_changed = original_location != form.cleaned_data["location"]
        try:
            candidate = update_candidate_record(
                candidate=candidate,
                user=request.user,
                values={field: form.cleaned_data[field] for field in form.fields},
            )
        except ValidationError as error:
            form.add_error(None, "; ".join(error.messages))
        else:
            refreshed_runs = (
                refresh_candidate_shortlists(candidate=candidate, user=request.user)
                if matching_inputs_changed
                else ()
            )
            messages.success(
                request,
                "Candidate details updated and audited."
                + (
                    f" Updated {len(refreshed_runs)} vacancy shortlist"
                    f"{'s' if len(refreshed_runs) != 1 else ''}."
                    if refreshed_runs
                    else ""
                ),
            )
            return redirect(
                _candidate_navigation(request, organization, candidate)[
                    "candidate_overview_url"
                ]
            )
    return render(
        request,
        "candidates/candidate_edit.html",
        {
            "organization": organization,
            "candidate": candidate,
            "form": form,
            **_candidate_navigation(request, organization, candidate),
        },
    )


@login_required
def candidate_source_edit(
    request,
    organization_slug: str,
    candidate_id: int,
    source_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    source = get_object_or_404(
        CandidateSource.objects.for_organization(organization),
        pk=source_id,
        candidate=candidate,
    )
    form = CandidateSourceEditForm(request.POST or None, instance=source)
    if request.method == "POST" and form.is_valid():
        try:
            update_candidate_source(
                source=source,
                user=request.user,
                values={field: form.cleaned_data[field] for field in form.fields},
            )
        except ValidationError as error:
            form.add_error(None, "; ".join(error.messages))
        else:
            messages.success(
                request, "Source and contact settings updated and audited."
            )
            return redirect(
                _candidate_navigation(request, organization, candidate)[
                    "candidate_overview_url"
                ]
            )
    return render(
        request,
        "candidates/candidate_source_edit.html",
        {
            "organization": organization,
            "candidate": candidate,
            "source": source,
            "form": form,
            **_candidate_navigation(request, organization, candidate),
        },
    )


@login_required
@require_POST
def candidate_profile_extract(
    request,
    organization_slug: str,
    candidate_id: int,
    document_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).filter(
            status__in=[Candidate.Status.ACTIVE, Candidate.Status.INACTIVE]
        ),
        pk=candidate_id,
    )
    document = get_object_or_404(
        CandidateDocument.objects.for_organization(organization),
        pk=document_id,
        candidate=candidate,
        deleted_at__isnull=True,
    )
    try:
        result = extract_candidate_profile(
            document=document,
            user=request.user,
        )
    except (AIGatewayError, ValidationError) as error:
        public_message = (
            "; ".join(error.messages)
            if isinstance(error, ValidationError)
            else str(error)
        )
        messages.error(request, public_message)
        return redirect(
            _candidate_navigation(request, organization, candidate)[
                "candidate_overview_url"
            ]
        )

    success_message = (
        "AI profile draft created after automatically correcting its source "
        "evidence. Review every excerpt before confirming it for matching."
        if result.evidence_repair_used
        else (
            "AI profile draft created. Review its evidence before confirming it "
            "for matching."
        )
    )
    messages.success(request, success_message)
    profile_url = reverse(
        "candidates:candidate-profile-detail",
        args=[organization.slug, candidate.pk, result.profile.pk],
    )
    navigation = _candidate_navigation(request, organization, candidate)
    if navigation["profile_return_to"]:
        profile_url += "?" + urlencode({"return_to": navigation["profile_return_to"]})
    return redirect(profile_url)


def _profile_skill_options(form, profile):
    retained_values = form["retained_skills"].value() or []
    if isinstance(retained_values, str):
        retained_values = [retained_values]
    retained_values = {str(value) for value in retained_values}
    return [
        {
            "value": str(index),
            "name": skill["name"],
            "evidence": skill["evidence"],
            "selected": str(index) in retained_values,
        }
        for index, skill in enumerate(profile.skills)
    ]


def _profile_detail_context(
    *,
    organization,
    candidate,
    profile,
    correction_form=None,
    correction_open=False,
    return_to="",
):
    origin_item = (
        CandidateIntakeItem.objects.for_organization(organization)
        .filter(
            candidate=candidate,
            accepted_document=profile.source_document,
            status=CandidateIntakeItem.Status.CREATED,
        )
        .order_by("-batch_id", "-id")
        .first()
    )
    intake_url = (
        reverse(
            "candidates:candidate-intake-detail",
            args=[organization.slug, origin_item.batch_id],
        )
        if origin_item
        else ""
    )
    return_to = return_to or intake_url
    missing_facts = []
    if not profile.relevant_experience_summary:
        missing_facts.append("Relevant experience summary")
    if not profile.location:
        missing_facts.append("Location")
    if profile.work_mode_preference == CandidateProfile.WorkMode.UNKNOWN:
        missing_facts.append("Work mode preference")
    if not profile.employment_type_preferences:
        missing_facts.append("Employment preferences")
    if not profile.availability:
        missing_facts.append("Availability")
    if not profile.languages:
        missing_facts.append("Languages")
    if not profile.education:
        missing_facts.append("Education")
    if not profile.certifications:
        missing_facts.append("Certifications")
    if correction_form is None:
        correction_form = CandidateProfileCorrectionForm(profile=profile)
    conflicts = candidate_profile_conflicts(candidate=candidate, profile=profile)
    return {
        "organization": organization,
        "candidate": candidate,
        "profile": profile,
        "profile_review_ambiguities": review_ambiguities(profile),
        "profile_classification_notes": classification_notes(profile),
        "return_is_intake": bool(intake_url and return_to == intake_url),
        "profile_versions": candidate.profile_versions.select_related(
            "source_document", "created_by"
        ),
        "profile_conflicts": conflicts,
        "profile_missing_facts": missing_facts,
        "profile_has_skill_years": any(
            skill.get("years_experience") is not None for skill in profile.skills
        ),
        "correction_form": correction_form,
        "profile_skill_options": _profile_skill_options(correction_form, profile),
        "correction_open": correction_open or bool(conflicts),
        "return_to": return_to,
    }


@login_required
def candidate_profile_detail(
    request,
    organization_slug: str,
    candidate_id: int,
    profile_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    profile = get_object_or_404(
        CandidateProfile.objects.for_organization(organization).select_related(
            "source_document",
            "created_by",
            "confirmed_by",
        ),
        pk=profile_id,
        candidate=candidate,
    )
    return render(
        request,
        "candidates/candidate_profile_detail.html",
        _profile_detail_context(
            organization=organization,
            candidate=candidate,
            profile=profile,
            return_to=(
                request.GET.get("return_to", "")
                if url_has_allowed_host_and_scheme(
                    request.GET.get("return_to", ""),
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                )
                else ""
            ),
        ),
    )


@login_required
def candidate_profile_correct(
    request,
    organization_slug: str,
    candidate_id: int,
    profile_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    profile = get_object_or_404(
        CandidateProfile.objects.for_organization(organization).select_related(
            "source_document"
        ),
        pk=profile_id,
        candidate=candidate,
    )
    if request.method == "GET":
        return redirect(
            "candidates:candidate-profile-detail",
            organization_slug=organization.slug,
            candidate_id=candidate.pk,
            profile_id=profile.pk,
        )
    form = CandidateProfileCorrectionForm(
        request.POST,
        profile=profile,
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                corrected = create_corrected_profile_version(
                    profile=profile,
                    user=request.user,
                    values=form.cleaned_data,
                )
                should_confirm = request.POST.get("intent") == "save_and_confirm"
                if should_confirm:
                    confirm_candidate_profile(profile=corrected, user=request.user)
        except ValidationError as error:
            form.add_error(None, "; ".join(error.messages))
        else:
            if should_confirm:
                refreshed_runs = refresh_candidate_shortlists(
                    candidate=candidate,
                    user=request.user,
                )
                messages.success(
                    request,
                    f"Corrections saved and profile v{corrected.version} confirmed."
                    + (
                        f" Updated {len(refreshed_runs)} vacancy shortlist"
                        f"{'s' if len(refreshed_runs) != 1 else ''}."
                        if refreshed_runs
                        else ""
                    ),
                )
            else:
                messages.success(
                    request,
                    f"Corrected profile v{corrected.version} saved as a draft.",
                )
            return_to = request.POST.get("return_to", "")
            if should_confirm and url_has_allowed_host_and_scheme(
                return_to,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(return_to)
            return redirect(
                "candidates:candidate-profile-detail",
                organization_slug=organization.slug,
                candidate_id=candidate.pk,
                profile_id=corrected.pk,
            )
    return render(
        request,
        "candidates/candidate_profile_detail.html",
        _profile_detail_context(
            organization=organization,
            candidate=candidate,
            profile=profile,
            correction_form=form,
            correction_open=True,
            return_to=request.POST.get("return_to", ""),
        ),
    )


@login_required
@require_POST
def candidate_profile_confirm(
    request,
    organization_slug: str,
    candidate_id: int,
    profile_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    profile = get_object_or_404(
        CandidateProfile.objects.for_organization(organization),
        pk=profile_id,
        candidate=candidate,
    )
    try:
        confirm_candidate_profile(profile=profile, user=request.user)
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
    else:
        refreshed_runs = refresh_candidate_shortlists(
            candidate=candidate,
            user=request.user,
        )
        messages.success(
            request,
            "Candidate profile confirmed. Its grounded facts and skill evidence "
            + (
                f"updated {len(refreshed_runs)} vacancy shortlist"
                f"{'s' if len(refreshed_runs) != 1 else ''}."
                if refreshed_runs
                else "are now available to deterministic matching."
            ),
        )
        return_to = request.POST.get("return_to", "")
        if url_has_allowed_host_and_scheme(
            return_to,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(return_to)
    return redirect(
        "candidates:candidate-profile-detail",
        organization_slug=organization.slug,
        candidate_id=candidate.pk,
        profile_id=profile.pk,
    )


@login_required
def candidate_cv_upload(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    form = CandidateCVUploadForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        try:
            document = upload_candidate_cv(
                candidate=candidate,
                user=request.user,
                uploaded_file=form.cleaned_data["cv_file"],
                retention_until=form.cleaned_data["retention_until"],
            )
        except CandidateDocumentUploadError as error:
            form.add_error("cv_file", error.public_message)
        else:
            messages.success(
                request,
                f"Uploaded and extracted {document.original_filename}.",
            )
            return redirect(
                "candidates:candidate-detail",
                organization_slug=organization.slug,
                candidate_id=candidate.pk,
            )

    return render(
        request,
        "candidates/candidate_cv_upload.html",
        {
            "organization": organization,
            "candidate": candidate,
            "form": form,
        },
    )


@login_required
def candidate_document_download(
    request,
    organization_slug: str,
    candidate_id: int,
    document_id: int,
):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    document = get_object_or_404(
        CandidateDocument.objects.for_organization(organization).select_related(
            "candidate"
        ),
        pk=document_id,
        candidate=candidate,
        deleted_at__isnull=True,
    )
    try:
        private_document = load_private_candidate_document(
            document=document,
            user=request.user,
        )
    except CandidateDocumentDeliveryError as error:
        messages.error(request, error.public_message)
        return redirect(
            "candidates:candidate-detail",
            organization_slug=organization.slug,
            candidate_id=candidate.pk,
        )

    response = FileResponse(
        BytesIO(private_document.content),
        as_attachment=True,
        filename=private_document.filename,
        content_type=private_document.content_type,
    )
    response["Cache-Control"] = "private, no-store, max-age=0"
    response["Pragma"] = "no-cache"
    response["X-Content-Type-Options"] = "nosniff"
    response["Content-Security-Policy"] = "sandbox"
    response["Cross-Origin-Resource-Policy"] = "same-origin"
    response["Referrer-Policy"] = "no-referrer"
    response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    record_audit_event(
        organization=organization,
        actor=request.user,
        action=AuditEvent.Action.CANDIDATE_DOCUMENT_DOWNLOADED,
        object_type=AuditEvent.ObjectType.CANDIDATE_DOCUMENT,
        object_id=document.pk,
    )
    return response


@login_required
def candidate_create(request, organization_slug: str):
    organization = _visible_organization(request, organization_slug)
    form = CandidateManualEntryForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        candidate_values = candidate_values_from_manual_form(form)
        source_values = source_values_from_manual_form(form)
        duplicate = CandidateDuplicateFinder(organization).find(
            email=candidate_values["email"],
            phone=candidate_values["phone"],
            source_reference=source_values["source_reference"],
        )
        if duplicate:
            reasons = ", ".join(duplicate.reasons)
            form.add_error(
                None,
                f"Possible duplicate of {duplicate.candidate.full_name} "
                f"(matched by {reasons}). No record was created.",
            )
        else:
            try:
                result = create_candidate_quick_add(
                    organization=organization,
                    user=request.user,
                    candidate_values=candidate_values,
                    source_values=source_values,
                    cv_file=form.cleaned_data["cv_file"],
                    document_retention_until=form.cleaned_data[
                        "document_retention_until"
                    ],
                )
            except CandidateDocumentUploadError as error:
                form.add_error("cv_file", error.public_message)
            else:
                suffix = " with a private CV" if result.document else ""
                messages.success(
                    request,
                    f"Created candidate {result.candidate.full_name}{suffix}.",
                )
                return redirect(
                    "candidates:candidate-list",
                    organization_slug=organization.slug,
                )

    return render(
        request,
        "candidates/candidate_form.html",
        {"organization": organization, "form": form},
    )


@login_required
def candidate_delete(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization).not_deleted(),
        pk=candidate_id,
    )
    if request.method == "POST":
        try:
            request_candidate_deletion(candidate=candidate, user=request.user)
        except ValidationError as error:
            messages.error(request, "; ".join(error.messages))
        else:
            messages.success(
                request,
                "Candidate deletion requested. The record is frozen until the "
                "request is cancelled or explicitly purged.",
            )
            return redirect(
                "candidates:candidate-detail",
                organization_slug=organization.slug,
                candidate_id=candidate.pk,
            )

    return render(
        request,
        "candidates/candidate_confirm_delete.html",
        {"organization": organization, "candidate": candidate},
    )


@login_required
def candidate_delete_execute(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    require_organization_admin(request.user, organization)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization),
        pk=candidate_id,
        status=Candidate.Status.DELETION_REQUESTED,
    )
    if request.method == "POST":
        try:
            delete_candidate(candidate=candidate, user=request.user)
        except (CandidateDeletionError, ValidationError) as error:
            public_message = (
                "; ".join(error.messages)
                if isinstance(error, ValidationError)
                else str(error)
            )
            messages.error(request, public_message)
        else:
            messages.success(request, "Candidate data was permanently purged.")
            return redirect(
                "audit:privacy-dashboard",
                organization_slug=organization.slug,
            )
    return render(
        request,
        "candidates/candidate_confirm_purge.html",
        {"organization": organization, "candidate": candidate},
    )


@login_required
@require_POST
def candidate_delete_cancel(request, organization_slug: str, candidate_id: int):
    organization = _visible_organization(request, organization_slug)
    require_organization_admin(request.user, organization)
    candidate = get_object_or_404(
        Candidate.objects.for_organization(organization),
        pk=candidate_id,
        status=Candidate.Status.DELETION_REQUESTED,
    )
    try:
        cancel_candidate_deletion(candidate=candidate, user=request.user)
    except ValidationError as error:
        messages.error(request, "; ".join(error.messages))
    else:
        messages.success(request, "Candidate deletion request cancelled.")
    return redirect(
        "candidates:candidate-detail",
        organization_slug=organization.slug,
        candidate_id=candidate.pk,
    )


@login_required
def candidate_import(request, organization_slug: str):
    organization = _visible_organization(request, organization_slug)
    form = CandidateCSVImportForm(request.POST or None, request.FILES or None)
    result = None

    if request.method == "POST" and form.is_valid():
        try:
            result = import_candidate_csv(
                uploaded_file=form.cleaned_data["csv_file"],
                organization=organization,
                user=request.user,
                source_defaults=source_values_from_import_form(form),
            )
        except CandidateImportFileError as error:
            form.add_error("csv_file", str(error))

    return render(
        request,
        "candidates/candidate_import.html",
        {"organization": organization, "form": form, "result": result},
    )


@login_required
def candidate_import_template(request, organization_slug: str):
    _visible_organization(request, organization_slug)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = (
        'attachment; filename="candidate-import-template.csv"'
    )
    writer = csv.writer(response)
    writer.writerow(CSV_HEADERS)
    return response
