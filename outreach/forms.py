import re
from copy import deepcopy

from django import forms

from matching.models import ReviewDecision

_UNSAFE_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _clean_plain_text(value: str) -> str:
    value = value.strip()
    if _UNSAFE_CONTROL_RE.search(value):
        raise forms.ValidationError("Remove unsupported control characters.")
    return value


class DecisionEmailGenerationForm(forms.Form):
    candidate_facing_guidance = forms.CharField(
        required=False,
        max_length=1_000,
        label="Anything the candidate should know?",
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text=(
            "Optional. Add only wording suitable for the candidate. Internal decision "
            "notes are never included."
        ),
    )
    follow_up_date = forms.DateField(
        required=False,
        label="Follow up by",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Optional. Used only for a revisit-later status update.",
    )

    def __init__(self, *args, decision: ReviewDecision, **kwargs):
        super().__init__(*args, **kwargs)
        self.decision = decision
        if decision.decision != ReviewDecision.Decision.REVISIT:
            self.fields.pop("follow_up_date")

    def clean_candidate_facing_guidance(self) -> str:
        return _clean_plain_text(self.cleaned_data["candidate_facing_guidance"])


class OutreachDraftEditForm(forms.Form):
    subject = forms.CharField(
        max_length=200,
        help_text="Use only organization-verified facts and wording.",
    )
    body = forms.CharField(
        max_length=5_000,
        widget=forms.Textarea(attrs={"rows": 14}),
        help_text=(
            "Plain text only. Saving creates a new immutable version for review "
            "before external use."
        ),
    )

    def clean_subject(self) -> str:
        return _clean_plain_text(self.cleaned_data["subject"])

    def clean_body(self) -> str:
        return _clean_plain_text(self.cleaned_data["body"])


class OutreachDraftApprovalForm(forms.Form):
    notes = forms.CharField(
        max_length=2_000,
        label="Final approval notes",
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Record what you checked before approving this exact draft.",
    )
    contact_permission_confirmed = forms.BooleanField(
        label=(
            "I verified the candidate's reason for storing data, consent when "
            "required, and allowed contact, and approve this exact subject and body."
        ),
    )

    def clean_notes(self) -> str:
        notes = _clean_plain_text(self.cleaned_data["notes"])
        if not notes:
            raise forms.ValidationError("Record final approval notes.")
        return notes


class VacancyEmailPreparationForm(forms.Form):
    decisions = forms.MultipleChoiceField(
        choices=(), label="Candidates", widget=forms.CheckboxSelectMultiple
    )
    candidate_facing_guidance = deepcopy(
        DecisionEmailGenerationForm.base_fields["candidate_facing_guidance"]
    )
    follow_up_date = deepcopy(DecisionEmailGenerationForm.base_fields["follow_up_date"])

    def __init__(self, *args, rows, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["decisions"].choices = [
            (str(row["decision"].pk), row["candidate"].full_name)
            for row in rows
            if row["can_prepare"]
        ]

    def clean_candidate_facing_guidance(self):
        return _clean_plain_text(self.cleaned_data["candidate_facing_guidance"])
