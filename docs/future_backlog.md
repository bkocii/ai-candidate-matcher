# Future Backlog

These ideas are explicitly outside the MVP and require separate approval.

The approved recruiter-efficiency work—reusable confirmed profiles,
exception-focused review, background batch extraction, and whole-shortlist
assessment generation—is part of the existing `REV-001`, `REV-002`, and
`PROD-003` roadmap scope. It is intentionally not placed in this future backlog.
Reviewed bulk CV candidate intake was separately approved and completed as
`INTAKE-001`; it is also not a future-backlog item.
The unified CV-first intake, exact CSV-to-CV mapping, optional-CV quick-add, and
explicit clean-profile batch confirmation were completed as `CR-004`; they are
also not future-backlog items.
Plain candidate source/privacy wording and stricter outreach eligibility were
completed as `CR-005`; organization retention policies and policy-derived dates
remain the separately approved `CR-002` scope rather than a future-backlog item.

- Authorized ATS integrations such as customer-approved Greenhouse or Lever access.
- Approved external candidate-source connectors.
- Email integration with exact-recipient verification and explicit send approval.
- Public self-service signup, organization onboarding, and invitation delivery.
- Subscription billing.
- Candidate self-service consent, correction, and deletion portal.
- Calendar and interview scheduling.
- Team comments, assignments, and service-level reminders.
- Embedding-based candidate retrieval backed by a persistent vector database.
- Feedback-assisted ranking with bias and quality evaluation.
- Multiple AI providers and customer-selected models.
- OCR for explicitly approved scanned-image CVs, with equivalent resource limits
  and privacy controls.
- Localization, including Albanian.
- Windows desktop edition reusing application-domain services.
- Mobile-friendly recruiter workflow or dedicated mobile app.
- Production ATS replacement capabilities.

No backlog item should be pulled into an active sprint merely because it appears easy.


## Hospitality vacancy requirement conversion — observed 2026-11-27

Status: CEFR comparison resolved by MT-058. Work-arrangement and alternative-
requirement conversion remain recorded for separate scope.

Browser inspection of Receptionist vacancy 50 found only one executable rule:
Language = English at B2 level or higher. MT-058 now separates
the language and explicit minimum CEFR level when evaluating existing rules. On-site Prishtina and rotating/weekend shifts
remain notes-only, so their presence in the description does not enforce them.
The vacancy also lists hotel reception experience and hotel front-desk experience
as separate must-haves although the source offers these as alternatives.

A later correction should represent genuine mandatory work arrangements safely
and preserve alternatives
without silently turning them into multiple mandatory requirements. Keep
profile confirmation separate from vacancy eligibility and human decisions.

MT-058 additionally resolves the observed hotel reception/front-desk synonym
duplication through controlled canonical aliases and one scoring weight. Broader
non-synonymous alternatives and executable work-arrangement requirements remain
separate future work.


### Email follow-up after MT-074 acceptance

MT-075 implements explicit safe retry for recognized nonacceptance and manual
Gmail check history. Bulk exact-draft sends, per-recruiter sender grants/personal
accounts, additional providers, and any further investigation of unresolved
network outcomes remain separate follow-up work. Do not bypass a unique decision claim by making a replacement decision.
