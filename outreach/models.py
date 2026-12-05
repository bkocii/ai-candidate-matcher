from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.db import models

from matching.models import ReviewDecision, ShortlistEntry
from organizations.models import Organization


def _user_can_query_outreach(user: object) -> bool:
    return bool(
        getattr(user, "is_authenticated", False) and getattr(user, "is_active", False)
    )


class OutreachDraftQuerySet(models.QuerySet):
    def for_organization(self, organization: Organization):
        return self.filter(
            shortlist_entry__match_run__requirements__vacancy__organization=(
                organization
            )
        )

    def visible_to(self, user: object):
        if not _user_can_query_outreach(user):
            return self.none()
        return self.filter(
            shortlist_entry__match_run__requirements__vacancy__organization__is_active=(
                True
            ),
            shortlist_entry__match_run__requirements__vacancy__organization__memberships__user=(
                user
            ),
            shortlist_entry__match_run__requirements__vacancy__organization__memberships__is_active=(
                True
            ),
        ).distinct()


class OutreachDraftRelatedQuerySet(models.QuerySet):
    def for_organization(self, organization: Organization):
        return self.filter(
            draft__shortlist_entry__match_run__requirements__vacancy__organization=(
                organization
            )
        )

    def visible_to(self, user: object):
        if not _user_can_query_outreach(user):
            return self.none()
        return self.filter(
            draft__shortlist_entry__match_run__requirements__vacancy__organization__is_active=(
                True
            ),
            draft__shortlist_entry__match_run__requirements__vacancy__organization__memberships__user=(
                user
            ),
            draft__shortlist_entry__match_run__requirements__vacancy__organization__memberships__is_active=(
                True
            ),
        ).distinct()


class OutreachDraft(models.Model):
    """Immutable generated or recruiter-edited outreach content snapshot."""

    class CreationMethod(models.TextChoices):
        AI_GENERATED = "ai_generated", "AI generated"
        RECRUITER_EDITED = "recruiter_edited", "Recruiter edited"

    shortlist_entry = models.ForeignKey(
        ShortlistEntry,
        on_delete=models.CASCADE,
        related_name="outreach_drafts",
    )
    review_decision = models.ForeignKey(
        ReviewDecision,
        on_delete=models.CASCADE,
        related_name="outreach_drafts",
    )
    version = models.PositiveIntegerField()
    schema_version = models.CharField(max_length=50)
    creation_method = models.CharField(
        max_length=30,
        choices=CreationMethod.choices,
        default=CreationMethod.AI_GENERATED,
    )
    parent_draft = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="revisions",
    )
    subject = models.CharField(max_length=200)
    body = models.TextField(validators=[MaxLengthValidator(5_000)])
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_outreach_drafts",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OutreachDraftQuerySet.as_manager()

    class Meta:
        ordering = ("-version", "-created_at", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("shortlist_entry", "version"),
                name="unique_outreach_draft_version_per_entry",
            ),
            models.CheckConstraint(
                condition=models.Q(version__gte=1),
                name="outreach_draft_version_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    creation_method__in=["ai_generated", "recruiter_edited"]
                ),
                name="outreach_draft_valid_creation_method",
            ),
        ]

    @property
    def organization(self) -> Organization:
        return self.shortlist_entry.organization

    def _snapshot_changed(self) -> bool:
        if not self.pk:
            return False
        persisted = type(self).objects.get(pk=self.pk)
        fields = (
            "shortlist_entry_id",
            "review_decision_id",
            "version",
            "schema_version",
            "creation_method",
            "parent_draft_id",
            "subject",
            "body",
            "created_by_id",
        )
        return any(
            getattr(self, field_name) != getattr(persisted, field_name)
            for field_name in fields
        )

    def clean(self) -> None:
        super().clean()
        if (
            self.shortlist_entry_id
            and self.review_decision_id
            and self.review_decision.shortlist_entry_id != self.shortlist_entry_id
        ):
            raise ValidationError(
                {"review_decision": "Use a decision for this shortlist entry."}
            )
        if self.review_decision_id and self.review_decision.decision not in {
            ReviewDecision.Decision.APPROVED,
            ReviewDecision.Decision.REVISIT,
            ReviewDecision.Decision.REJECTED,
        }:
            raise ValidationError(
                {"review_decision": "Email drafts require a supported decision."}
            )
        if self.parent_draft_id:
            if self.parent_draft.shortlist_entry_id != self.shortlist_entry_id:
                raise ValidationError(
                    {"parent_draft": "Use a prior draft for this shortlist entry."}
                )
            if self.parent_draft.version >= self.version:
                raise ValidationError(
                    {"parent_draft": "The parent draft must be an earlier version."}
                )
        if (
            self.creation_method == self.CreationMethod.RECRUITER_EDITED
            and not self.parent_draft_id
        ):
            raise ValidationError(
                {"parent_draft": "Recruiter-edited drafts require a parent version."}
            )
        if (
            self.creation_method == self.CreationMethod.AI_GENERATED
            and self.parent_draft_id
        ):
            raise ValidationError(
                {"parent_draft": "AI-generated drafts do not use a parent version."}
            )
        self.subject = self.subject.strip()
        self.body = self.body.strip()
        if not self.subject:
            raise ValidationError({"subject": "Enter a non-blank subject."})
        if not self.body:
            raise ValidationError({"body": "Enter a non-blank message body."})

    def save(self, *args, **kwargs) -> None:
        if self._snapshot_changed():
            raise ValidationError(
                "Outreach drafts are immutable; create a new version."
            )
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.shortlist_entry} — outreach draft v{self.version}"


class OutreachDraftApproval(models.Model):
    """Immutable human approval of the exact content in one draft version."""

    draft = models.OneToOneField(
        OutreachDraft,
        on_delete=models.CASCADE,
        related_name="final_approval",
    )
    notes = models.TextField(validators=[MaxLengthValidator(2_000)])
    contact_permission_confirmed = models.BooleanField()
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="approved_outreach_drafts",
    )
    approved_at = models.DateTimeField(auto_now_add=True)

    objects = OutreachDraftRelatedQuerySet.as_manager()

    class Meta:
        ordering = ("-approved_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(contact_permission_confirmed=True),
                name="outreach_approval_confirms_contact_permission",
            )
        ]

    @property
    def organization(self) -> Organization:
        return self.draft.organization

    def _snapshot_changed(self) -> bool:
        if not self.pk:
            return False
        persisted = type(self).objects.get(pk=self.pk)
        fields = (
            "draft_id",
            "notes",
            "contact_permission_confirmed",
            "approved_by_id",
        )
        return any(
            getattr(self, field_name) != getattr(persisted, field_name)
            for field_name in fields
        )

    def clean(self) -> None:
        super().clean()
        self.notes = self.notes.strip()
        if not self.notes:
            raise ValidationError({"notes": "Record final approval notes."})
        if not self.contact_permission_confirmed:
            raise ValidationError(
                {
                    "contact_permission_confirmed": (
                        "Confirm the recorded source, consent when required, and "
                        "allowed contact before final approval."
                    )
                }
            )

    def save(self, *args, **kwargs) -> None:
        if self._snapshot_changed():
            raise ValidationError(
                "Final outreach approvals are immutable; approve a new draft version."
            )
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Final approval — {self.draft}"


class OutreachDraftAction(models.Model):
    """Immutable record of an exact-draft external-use action."""

    class ActionType(models.TextChoices):
        EMAIL_APP = "email_app", "Open in email app"
        COPY = "copy", "Copy"
        EXPORT = "export", "Export"

    draft = models.ForeignKey(
        OutreachDraft,
        on_delete=models.CASCADE,
        related_name="manual_actions",
    )
    action_type = models.CharField(max_length=20, choices=ActionType.choices)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="outreach_draft_actions",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OutreachDraftRelatedQuerySet.as_manager()

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(action_type__in=["email_app", "copy", "export"]),
                name="outreach_action_valid_type",
            )
        ]

    @property
    def organization(self) -> Organization:
        return self.draft.organization

    def _snapshot_changed(self) -> bool:
        if not self.pk:
            return False
        persisted = type(self).objects.get(pk=self.pk)
        return any(
            getattr(self, field_name) != getattr(persisted, field_name)
            for field_name in ("draft_id", "action_type", "actor_id")
        )

    def clean(self) -> None:
        super().clean()
        if (
            self.draft_id
            and not OutreachDraftApproval.objects.filter(
                draft_id=self.draft_id
            ).exists()
        ):
            raise ValidationError(
                {"draft": "Only a finally approved draft can be used externally."}
            )

    def save(self, *args, **kwargs) -> None:
        if self._snapshot_changed():
            raise ValidationError("Outreach action history is immutable.")
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.get_action_type_display()} — {self.draft}"


class GmailAccount(models.Model):
    """One organization-owned sender; encrypted authorization is never rendered."""

    organization = models.OneToOneField(
        Organization, on_delete=models.CASCADE, related_name="gmail_account"
    )
    email = models.EmailField()
    encrypted_credentials = models.TextField(blank=True)
    generation = models.UUIDField()
    is_active = models.BooleanField(default=True)
    needs_reconnect = models.BooleanField(default=False)
    connected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    updated_at = models.DateTimeField(auto_now=True)


class GmailAccountEvent(models.Model):
    """Content-free account-management audit retained after disconnect."""

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    action = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)


class GmailDelivery(models.Model):
    """Immutable attempt snapshots; per-decision sequence fences retries."""

    class Status(models.TextChoices):
        SENDING = "sending", "Sending / outcome not yet confirmed"
        ACCEPTED = "accepted", "Sent · accepted by Gmail"
        FAILED = "failed", "Failed · not accepted"
        UNKNOWN = "unknown", "Outcome unknown · check Gmail before any follow-up"

    decision = models.ForeignKey(
        ReviewDecision, on_delete=models.CASCADE, related_name="gmail_deliveries"
    )
    attempt = models.PositiveIntegerField(default=1)
    retry_after = models.DateTimeField(null=True, blank=True)
    draft = models.ForeignKey(
        OutreachDraft, on_delete=models.CASCADE, related_name="gmail_deliveries"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    sender = models.EmailField()
    recipient = models.EmailField()
    account_generation = models.UUIDField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.SENDING
    )
    provider_message_id = models.CharField(max_length=255, blank=True)
    failure_code = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    status__in=["sending", "accepted", "failed", "unknown"]
                ),
                name="gmail_delivery_valid_status",
            ),
            models.UniqueConstraint(
                fields=["decision", "attempt"], name="gmail_unique_decision_attempt"
            ),
            models.CheckConstraint(
                condition=models.Q(attempt__gte=1), name="gmail_attempt_positive"
            ),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            previous = type(self).objects.get(pk=self.pk)
            snapshot = (
                "decision_id",
                "draft_id",
                "actor_id",
                "sender",
                "recipient",
                "account_generation",
                "attempt",
                "created_at",
            )
            if any(getattr(previous, key) != getattr(self, key) for key in snapshot):
                raise ValidationError("Gmail delivery snapshots are immutable.")
            if previous.status != self.Status.SENDING:
                raise ValidationError("A completed Gmail outcome cannot be rewritten.")
        super().save(*args, **kwargs)

    @property
    def reconciliation(self):
        events = list(self.resolutions.all())
        return events[0] if events else None

    @property
    def status_label(self):
        resolution = self.reconciliation
        if resolution:
            if resolution.outcome == "sent":
                return "Sent · confirmed by recruiter"
            if self.status in {self.Status.SENDING, self.Status.UNKNOWN}:
                return "Unconfirmed · checked in Gmail"
        return self.get_status_display()

    @property
    def failure_message(self):
        return {
            "reconnect_required": (
                "Ask an administrator to reconnect Gmail before retrying."
            ),
            "authorization_unavailable": (
                "Gmail authorization was unavailable. Check the account."
            ),
            "mailbox_changed": "The sender changed. Review the current account.",
            "inputs_changed": (
                "Candidate details or contact permission changed. Review them."
            ),
            "provider_rejected_400": "Gmail rejected the message. Review its content.",
            "provider_rejected_403": "Check account permissions or sending limits.",
            "provider_rejected_404": "Gmail could not find the mailbox resource.",
            "provider_rejected_429": (
                "Gmail's sending limit was reached. Wait before retrying; "
                "the limit may last longer."
            ),
        }.get(
            self.failure_code,
            "Message acceptance is unconfirmed. Check Gmail before any follow-up.",
        )


class GmailDeliveryResolution(models.Model):
    """Append-only human evidence; never rewrites a provider outcome."""

    class Outcome(models.TextChoices):
        SENT = "sent", "Found in Gmail Sent"
        NOT_FOUND = "not_found", "Checked Gmail, still unconfirmed"

    delivery = models.ForeignKey(
        GmailDelivery, on_delete=models.CASCADE, related_name="resolutions"
    )
    sequence = models.PositiveIntegerField()
    outcome = models.CharField(max_length=20, choices=Outcome.choices)
    notes = models.TextField(validators=[MaxLengthValidator(1000)])
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-sequence", "-pk")
        constraints = [
            models.UniqueConstraint(
                fields=["delivery", "sequence"], name="gmail_unique_resolution_sequence"
            ),
            models.CheckConstraint(
                condition=models.Q(outcome__in=["sent", "not_found"]),
                name="gmail_resolution_valid_outcome",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("Gmail resolution history is immutable.")
        self.full_clean()
        super().save(*args, **kwargs)
