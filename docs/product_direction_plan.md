# Product Direction Plan

Status: Approved direction; implementation scope must be reviewed and approved
one task at a time.

Recorded: 2026-09-21.

## Product identity

AI Candidate Matcher is an **AI shortlist engine and recruiter review
workspace**, not a full applicant-tracking system.

The product promise is:

> Give the application a vacancy and a set of lawfully held CVs. Receive an
> explainable ranked shortlist, then review the exceptions and make the final
> human decision.

The primary target is a small recruitment agency or internal recruitment team
that receives enough CVs for manual screening to be slow, but does not need a
large enterprise ATS implementation.

## Minimum-effort recruiter principle

The product must be designed for recruiters who want to spend as little time as
possible on administration and repetitive screening. AI and background work
should do the bulk of extraction, comparison, evidence linking, ranking, and
exception detection. The routine recruiter experience should be:

**Provide vacancy → upload CVs → receive ranked results → review exceptions →
confirm decisions**

Use sensible defaults, vacancy context, bulk actions, reuse of confirmed facts,
and automatic progress wherever they are safe. Do not require recruiters to
re-enter known information, approve every clean intermediate AI action, or move
through several screens to obtain a shortlist. Reliability remains the
constraint: evidence grounding, tenant isolation, explicit candidate reuse,
contact permission, currentness checks, and the final human decision must not be
removed merely to save a click.

## Intended client experience

The default delivery model is a hosted web application operated by the platform
owner:

1. The platform owner creates the organization and its first administrator.
2. The client receives the application URL and login details; the client does
   not need to buy a domain or operate a server.
3. The organization administrator can add recruiters and optional hiring
   clients.
4. A recruiter creates a vacancy, uploads the CVs received for that vacancy,
   reviews extraction exceptions, and receives a ranked shortlist.
5. The recruiter remains responsible for candidate reuse, decisions, and any
   outreach action.

Shared multi-tenant SaaS is the normal long-term model. A separately hosted
instance may later be offered to clients with stricter procurement or isolation
requirements. Self-hosting is not the default first-client path.

## Platform access and client terms

- Platform ownership is an operator capability, not tenant membership.
- A platform owner creates the organization and its first administrator, but a
  platform-owner account must not receive normal membership in a real client
  organization.
- Platform owners use a separate internal/demo organization and non-platform
  test account for ordinary product testing.
- Django superuser and infrastructure access remain exceptional technical
  capabilities for recovery, security, or client-requested support; they are
  not routine recruitment-data access.
- A later support-access workflow should be client-approved, purpose-recorded,
  time-limited, visible, revocable, and audited.
- Before real onboarding, the client must accept a service agreement and data-
  processing agreement covering authorized technical access, confidentiality,
  subprocessors including hosting and AI providers, incident handling,
  retention/deletion, export, and termination. Final legal text requires review
  by qualified counsel for the operating jurisdiction.

The application already separates platform pages from tenant content, but the
existing administrator-membership workflow can still link a platform-owner
account. `ACCESS-001` will close that narrow gap before any real client is
onboarded.

## Candidate retention direction

The existing retention policy, staged candidate deletion, legal holds,
exceptions, audit events, and dry-run lifecycle tools remain the foundation.
The client-readiness refinement must add a low-effort candidate-level default
suited to a reusable talent pool:

- Active recruitment prevents scheduled candidate expiry.
- An inactive reusable candidate defaults to review/deletion **24 months after
  the last meaningful activity**; an organization may choose a shorter 12-month
  period. Indefinite retention is not a normal option.
- Meaningful activity must represent a deliberate, lawful new purpose, such as
  an authorized new application/consideration, renewed candidate permission, or
  documented candidate contact. Viewing a profile, background processing, or an
  automatic AI run must not silently restart the clock.
- Organization administrators receive a warning 30 days before expiry. An
  extension requires a recorded valid reason or renewed permission rather than
  a convenience-only click.
- A valid deletion request is handled independently of the ordinary schedule,
  subject to documented legal-hold or legal-retention requirements.
- On customer termination, provide a 30-day export window, then delete live
  tenant data. Deployment documentation must define backup expiry and restoration
  handling so deleted data is not silently reintroduced; the target maximum
  backup rotation period is 30 days unless a reviewed legal requirement says
  otherwise.
- Initial irreversible processing should prefer complete deletion of personal
  candidate content over partial anonymization that could leave identity in CVs,
  evidence excerpts, notes, assessments, or outreach. A content-free deletion
  audit record may remain.

The exact event calculation, migration, dependency preview, and deletion scope
must be agreed during `RET-001`; this direction does not authorize automatic
purge code by itself.

## Data ownership and separation

- The organization remains the tenant and authorization boundary.
- Recruiters belong to the organization, not directly to hiring clients.
- Hiring clients are internal organization-owned customer references.
- A vacancy belongs to the organization and may belong to one hiring client.
- A candidate profile belongs to the organization and is reusable; it is not
  duplicated merely because the candidate is considered for another vacancy.
- Candidate consideration for a vacancy is a separate relationship carrying
  the vacancy-specific source/application context, assessment, status,
  shortlist decision, notes, and history.
- Every intake must preserve its original vacancy, hiring client where present,
  batch, source, and later reuse history.

The detailed implementation task must inspect the current models before choosing
whether to extend an existing shortlist/intake relationship or introduce a new
candidate-vacancy record. This document approves the product behavior, not an
unreviewed schema.

## Vacancy-centric core workflow

The intended routine journey is:

**Hiring client → vacancy → upload CVs → extract profiles → evaluate and rank →
review exceptions → shortlist**

The vacancy page should normally show **Candidates for this vacancy**, not the
entire organization candidate pool. A secondary **Add from candidate pool**
action should allow deliberate reuse of existing candidates.

CVs uploaded from a vacancy must automatically retain that vacancy and intake
batch as their original application context. Confirmed profiles remain reusable
organization-level records.

### `FLOW-001` approved intake behavior — 2026-09-22

- Routine intake starts from one vacancy and presents CV upload as the only
  required recruiter input. The current visible **Shared details** step is
  removed from this path.
- The application records the vacancy, optional hiring client, intake batch,
  uploaded file, and a plain automatic source label such as **CV received for
  [vacancy]**. Provenance is system-recorded, not inferred by AI.
- A CV received for a vacancy is treated as contactable for that application.
  Store the contact scope as **This vacancy only** and allow vacancy-related
  contact without asking the recruiter to record consent on every upload.
  Never translate receipt of a CV into consent or permission for unrelated
  future roles.
- The organization's approved recruitment-processing basis is configured once
  by an administrator/onboarding policy and applied behind the scenes. AI must
  not choose a lawful basis. If the organization has no approved basis, the
  record is visibly marked for privacy review rather than silently asserting
  one.
- Candidate, source, and document review dates inherit the organization
  retention policy. Per-upload dates, consent, contact permission, and privacy
  notes are not shown in routine intake; authorized users can inspect or amend
  exceptions later on the candidate/source record.
- Candidates and confirmed profiles remain organization-owned. The vacancy link
  is a separate consideration/application record with its own provenance,
  assessment, decision, contact scope, and history.
- An unambiguous existing organization candidate may be reused without
  duplicating the profile, but the upload still creates a new vacancy context
  and assessment. Conflicting or fuzzy identity matches require recruiter
  confirmation; the system never silently merges people.
- Cross-vacancy reuse remains explicit. **This vacancy only** permits contact
  about the current application, not rediscovery outreach for another role.
- Tenant isolation, private-file validation, evidence review, audit history,
  deletion safeguards, and human hiring decisions remain unchanged. Intake
  never auto-rejects, auto-shortlists, or contacts a candidate.

Generic talent-pool imports may retain advanced source/privacy controls because
they do not have a vacancy that supplies application purpose and contact scope.
These controls are secondary, not part of the routine vacancy workflow.

### Unified candidate-CV entry — 2026-10-05

The Candidates-page and vacancy-page CV actions now share one compact upload
surface. The Candidates-page version offers an optional open vacancy. Selecting
one applies the same automatic source, organization-approved processing basis,
and **This vacancy only** contact scope as entering from the vacancy itself.
Without a vacancy, source and privacy remain explicit, with consent and notes
collapsed under additional details. Per-upload retention dates and the optional
CSV-to-CV mapper are no longer routine intake UI.

The same intake detail URL also owns AI-profile progress and confirmation.
While the separately supervised worker runs, the page refreshes automatically,
then shows each candidate's status, a collapsed profile preview or bounded
problem reason, retry access, and one **Confirm ready profiles** action. Job and
standalone profile-batch pages remain diagnostic/history destinations, not
required recruiter steps. Confirmation is never automatic.

## Candidate discovery and reuse

Candidates must not be permanently assigned to one role. Search and suggestions
should instead use supported structured facts such as likely roles, skills,
seniority, and experience areas.

When another vacancy is similar, the system may show **Potential existing
matches** from earlier batches or the wider organization pool. Reuse across
vacancies or hiring clients must always be an explicit recruiter action:

**AI suggests → recruiter reviews → recruiter adds candidate to the vacancy**

The system must not silently move, submit, shortlist, or contact a candidate for
another hiring client. Original provenance and permission/consent state remain
visible and enforceable.

## Matching and review direction

- Preserve deterministic hard constraints and evidence-backed AI assessments.
- Continue improving controlled semantic equivalence where benchmarks expose
  genuine misses; do not replace inspectable matching with unrestricted fuzzy
  or substring matching.
- Make the ranked shortlist the central output for each vacancy.
- Show concise reasons, evidence, missing requirements, and uncertainty beside
  the ranking.
- Default recruiter attention to ambiguous, unsupported, changed, or borderline
  cases while keeping all candidates inspectable.
- Never auto-reject candidates or convert an AI recommendation into a hiring
  decision.

## Outreach direction

The routine experience should feel like:

**Shortlist → create or edit outreach → open in email app/copy/export**

The interface may combine routine confirmations and remove redundant screens,
but it must preserve currentness checks, exact-recipient visibility, contact
permission, consent/lawful-source rules, an exact reviewed draft, and an audited
human action. Integrated email sending remains outside the current MVP unless
approved separately.

## AI credential strategy

AI credentials belong to an organization configuration, never to individual
recruiters.

The intended resolution order is:

1. Use an enabled organization-owned provider/API-key configuration when one is
   present.
2. Otherwise use the existing platform environment configuration.

Platform-managed AI remains the simplest client experience. Optional
organization-level bring-your-own-key (BYOK) reduces platform variable-cost risk
and supports stricter client procurement needs. The first implementation must
add only this override and fallback; it must not add billing, per-user keys,
provider marketplaces, or complex quotas.

Secrets must be encrypted or held by an appropriate secret manager, restricted
to organization administrators, and never displayed in full after saving.

## Implementation sequence

Each item requires a detailed design and acceptance-criteria review before code
changes begin.

### Phase A — Stable baseline

- `DIR-001` Record the focused product direction and close the completed manual-
  review pass. **Complete — 2026-09-21.**
- `DIR-002` Record the minimum-effort AI experience, operator-access boundary,
  client agreement requirement, and long-gap candidate-retention direction.
  **Complete — 2026-09-21; documentation only.**
- The user runs the complete local quality command against this baseline.

### Phase B — Vacancy-centric candidate workflow

- `FLOW-001` Bind normal CV intake to a vacancy and preserve original
  application/batch provenance while keeping one reusable organization candidate.
- `VAC-001` Simplify vacancy creation into one AI-first path: choose an optional
  hiring client, enter a title, provide the description by paste or validated
  PDF/DOCX/TXT upload, create and analyze, review a compact requirements draft,
  then confirm/open and continue directly to vacancy-scoped CV upload. Preserve
  manual draft fallback, immutable source/history, and explicit confirmation.
  **Complete — 2026-09-23.**
- `FLOW-002` Make vacancy views default to candidates associated with that
  vacancy and provide a separate organization-pool entry point. **Complete —
  2026-09-24.**
- `FLOW-003` Add deliberate **Add from candidate pool** and cross-vacancy reuse
  with permission and provenance checks. **Complete — 2026-09-25.**

### Phase C — Shortlist and recruiter experience

- `MATCH-005` Add supported role/seniority discovery and improve measured
  semantic matching without weakening deterministic evidence rules. **Complete
  — 2026-09-25.** Controlled, evidence-backed role and seniority signals order
  equal skill scores only; missing values require verification and never fail.
- `MATCH-006` Make a concise ranked, evidence-backed shortlist the vacancy's
  central result. **Complete — 2026-09-26.** The vacancy page now owns the
  routine ranked result; profile confirmation refreshes it automatically,
  while AI assessment remains one explicit bulk action and recruiter decisions
  remain separate.
- `REV-003` Extend exception-focused review across intake, matching, and ranking
  while retaining individual human decisions. **Complete — 2026-09-26.** The
  default queue shows actionable exceptions, decisions use compact controls,
  and successful review advances to the next candidate.
- `OUT-003` Simplify the outreach interface without removing permission,
  currentness, exact-draft, or human-action safeguards. Approved email purposes
  are outreach for an approved candidate, a revisit/status update, and a
  respectful rejection. Every draft is optional and recruiter-triggered;
  internal decision notes are never copied into prompts or emails. **Complete
  — 2026-09-26.**

### Phase D — Client readiness

- `ACCESS-001` Prevent platform-owner accounts from receiving normal membership
  in real client organizations; retain separate internal/demo use through a
  non-platform test account and exceptional documented technical access.
- `RET-001` Extend the existing candidate retention workflow with a configurable
  24-month inactive-talent-pool default, 12-month shorter option, meaningful-
  activity calculation, 30-day warning, and reviewed deletion/offboarding rules.
- `AI-007` Add optional organization-level BYOK with platform configuration as
  the backward-compatible fallback.
- `PRIV-001` Re-audit tenant isolation, private CV authorization, candidate
  deletion/retention, provenance, AI-provider disclosure, and audit coverage for
  the new relationships.
- `LEGAL-001` Prepare service/data-processing agreement inputs, subprocessor and
  operator-access disclosures, and a client onboarding acceptance record for
  qualified legal review.
- `DEPLOY-001` Document hosted-SaaS onboarding plus the optional dedicated-
  instance path for stricter clients.

## Deferred or excluded scope

- `DEMO-002` is deferred until the revised core workflow reaches an agreed
  positioning checkpoint, so client-facing material describes the product being
  built rather than the superseded workflow.
- Public signup, subscription billing, full ATS lifecycle management, interview
  scheduling, payroll/HR features, per-recruiter AI keys, and automatic outreach
  sending remain outside this plan.

## Next activity

`FLOW-001` was implemented on 2026-09-22. Routine vacancy intake now requires
only CV upload, records a separate vacancy application and **This vacancy only**
contact scope, inherits the organization-approved processing basis, reuses exact
unambiguous candidates/documents safely, and leaves generic talent-pool intake
as the secondary advanced path. Automatic candidate review dates remain blank
until `RET-001` supplies the approved meaningful-activity calculation rather
than borrowing unrelated operational-cleanup durations.

`VAC-001` was implemented on 2026-09-23 and its routine flow was simplified on
2026-10-02. The create page now accepts exactly one
pasted or validated PDF/DOCX/UTF-8 TXT source, preserves extracted text plus
safe filename/type/hash provenance without retaining the raw vacancy file, and
runs AI extraction through **Analyze vacancy with AI**. AI failure retains one
manual draft and opens the same review page for completion. One consistent-width
review page contains editable essentials, eligibility choices, additional
details, and original input; **Save vacancy and add candidates** atomically
confirms/opens and continues to the vacancy-scoped intake delivered by
`FLOW-001`. The routine create page no longer offers the separate no-AI draft
path.

The 2026-10-03 consistency refinement treats learning topics and credentials
awarded by an advertised programme as outcomes rather than applicant
requirements. An explicit title inside the source is canonical, so a temporary
form title cannot make an uploaded copy differ from pasted text. Equivalent
source text receives one organization-scoped, policy-versioned normalized
extraction snapshot. Unknown/other role plus unknown seniority remain internal
unknowns and redundant programme-role or unstated-experience warnings are
omitted from routine review.

The 2026-09-23 browser refinement makes those essentials editable and places
explicit structured eligibility selections on the compact review itself. The
same confirmation submit saves the reviewed values and rules before opening and
continuing. Exact controlled normalization also reduces **Professional Python
development experience** to atomic **Python**; it does not introduce fuzzy
skill matching.

`FLOW-002` was implemented on 2026-09-24. Vacancy detail, vacancy candidates,
deterministic filtering, and shortlist generation now use only active candidates
explicitly associated through `CandidateVacancyConsideration`. The wider
organization candidate pool remains separately accessible and is never silently
included. Historical shortlists remain discoverable; the input-signature version
was advanced so results generated from the earlier organization-wide population
are visibly stale.

`FLOW-003` was implemented on 2026-09-25. An open vacancy now provides **Add
from candidate pool**, with search and bulk selection on one compact page.
Candidates already associated with the vacancy are excluded. Inactive candidates
and records without valid **Future roles allowed** permission remain visible but
cannot be selected, with the blocking reason shown. Every accepted selection
creates an explicit candidate-pool consideration with actor, time, vacancy, and
the original permitted source; it does not duplicate candidate/source records or
regenerate a shortlist automatically. The changed candidate set makes earlier
shortlists visibly stale.

`MATCH-005` was implemented on 2026-09-25. Vacancy and CV extraction now capture
controlled role family and seniority only from explicit title evidence. The
shortlist shows both sides' evidence and uses matched, unknown, then different
as tie-breakers only after the unchanged numeric skill score. Unknown values are
labelled **Needs verification**; role/seniority never change eligibility.

`MATCH-006` was implemented on 2026-09-26. Confirming the ready profiles from a
vacancy intake generates one current deterministic shortlist and returns to the
vacancy. The central result shows rank, skill score, role/seniority signals,
eligibility, and AI-assessment status with one **Review candidate** action per
current row. Stale results offer **Update shortlist**; excluded candidates,
technical score evidence, and historical runs stay in disclosures. AI
assessment remains a single explicit bulk action, and no rejection, outreach,
or hiring decision is automated.

`REV-003` was implemented on 2026-09-26. **Reviews** now defaults to actionable
profile conflicts/ambiguities, changed inputs, unknown eligibility facts,
role/seniority verification, and AI gaps or uncertainties. Routine pending and
completed decisions stay on separate tabs. Each row has one **Review candidate**
action; technical evidence and history remain collapsed. Approval can use a
visible standard audit note, while rejection and revisit require a short reason.
Saving advances to the next eligible candidate and returns to the vacancy when
the list is complete. Decisions remain individual and human-controlled.

The approved `OUT-003` scope adds optional candidate-facing emails for approved,
revisit, and rejected decisions. Revisit uses a neutral status update and may
include a follow-up date; rejection uses respectful neutral wording. Internal
decision notes, AI scores, ranking, gaps, and sensitive reasoning are never
copied automatically. Candidate-facing guidance, if added, is a separate field.
All drafts remain editable, permission-checked, explicitly triggered, and never
automatically sent.

`OUT-003` was implemented on 2026-09-26. The next implementation checkpoint is
`ACCESS-001`, before onboarding a real client organization.

`VAC-001` followed `FLOW-001` because its final **Save vacancy and add
candidates** action requires the vacancy-scoped intake destination.
The compact review and exact upload validation behavior now reuse the existing
hardened document services.

### `VAC-001` approved behavior

- The create page contains optional hiring client, required title, pasted job
  description, and one vacancy-document upload control.
- Exactly one description source is required: pasted text or one PDF, DOCX, or
  UTF-8 TXT file. Supplying neither or both returns a clear form error.
- Upload validation is bounded and content-aware. Reuse/generalize the hardened
  PDF/DOCX safety and extraction logic; add bounded UTF-8 text handling. Reject
  oversized, encrypted, unsafe, corrupt, empty, scanned/no-text, mismatched, or
  unsupported input with recruiter-safe messages.
- Preserve extracted source text and safe upload provenance. The raw vacancy file
  does not need to be retained in the first version.
- The primary action is **Analyze vacancy with AI**. It creates the draft and
  runs AI requirement extraction without a separate recruiter action.
- AI failure preserves a usable manual draft and opens the same review page for
  safe manual completion; it must not discard the vacancy or create duplicate
  drafts.
- The single compact review page contains essential matching requirements,
  eligibility selections, less-common details, AI uncertainties, and original
  input. All sections share one width; additional details may remain collapsed
  when no attention is required.
- The routine final action is **Save vacancy and add candidates**. It confirms the exact
  reviewed requirements, opens a draft vacancy atomically, and redirects to the
  `FLOW-001` vacancy intake page. It does not evaluate candidates automatically.
- The visible **Save draft without AI**, intermediate save/review, and
  confirm-without-upload branches are removed from routine creation. Existing
  correction/history services remain available where needed.
- Existing tenant authorization, immutable confirmed versions, correction
  drafts, deterministic eligibility boundaries, safe AI usage events, and
  provider-free tests remain intact.


## MT-074 — Organization Gmail and explicit individual sending (2026-12-03)

User confirmed Gmail self-test authorization and receipt and approved the next
milestone. Adds one administrator-managed shared Gmail account per organization,
PKCE/offline authorization, separately encrypted refresh/access credentials,
automatic access-token renewal, reconnect/disconnect and content-free account
audit. All active organization recruiters may use this sender, as explicitly
stated before connection. New routes: `/organizations/<slug>/email-accounts/`
and `/integrations/gmail/account/callback/`.

Each saved draft offers **Review and send with Gmail** to a dedicated exact
sender/recipient/content confirmation page. Only explicit POST approves and
sends. Signed ten-minute confirmation binds tenant/actor/content/recipient/mailbox
generation. Current draft/decision/eligibility/contact/membership are rechecked
before claim and again after refresh. A durable unique decision claim prevents
repeat/concurrent sends across draft revisions. No automatic provider replay,
retry, bulk send, inbox reading or automatic outreach. Gmail acceptance, explicit
failure and uncertain outcomes remain distinct; a crash leaves an unresolved
claim that blocks duplicates. All attempts, including failures, currently block
resend until a later safe retry/reconciliation feature. Original sent content is
retained when later draft versions are viewed. Manual external handoffs warn of
possible earlier use. Existing email-app/copy/export remains available.

Migration `outreach.0004` adds account, account event and delivery records. New
GMAIL settings and stable separate Fernet key are required; no credentials are
included. Google Cloud gets an additional callback; old self-test sessions are
not migrated. See `docs/gmail_setup.md` for setup, limitations and manual cases.
The standalone test remains development-only. Persistent production connections
require valid HTTPS configuration and Google public-use requirements. Google
Testing authorizations may expire after seven days despite token refresh.

Verification: full `uv run python scripts/check.py` passed with 787 tests,
including 27 new Gmail delivery cases, plus Django/system/deployment/static,
migration drift, Ruff and dependency compatibility checks.
Persistent browser/OAuth/recipient retest
pending on the user's private local installation. No live candidate email was
sent during implementation.


## MT-075 — Safe Gmail retry and outcome checks (2026-12-04)

User requested the next email reliability step before bulk sending. Extends
GmailDelivery from a unique decision record to numbered per-decision attempts,
with unique `(decision, attempt)` and organization-lock serialization. Existing
records migrate in place as attempt 1. Signed send confirmations bind the previous
attempt, so repeat/concurrent submissions cannot create a hidden retry. Current
saved draft, recipient, sender generation, decision/eligibility/contact and
membership checks remain mandatory. Only recognized definite nonacceptance
codes permit a fresh explicit **Approve and retry email**; accepted, processing,
unknown and old ambiguous generic rejection outcomes stay blocked. New 429
failures enforce at least a one-minute wait, with longer quota delays possible.
No automatic network/HTTP retry or replay is added.

Adds immutable GmailDeliveryResolution observations, signed user/tenant/attempt/
revision-bound confirmations and internal evidence notes. Recruiters can record
**Found matching message in Sent** or **Checked — still unconfirmed** for unknown
outcomes; processing claims expose checks only after ten minutes. A not-found
observation never permits resend. A later found observation can be appended.
Original provider outcomes and draft snapshots stay immutable. Effective status
appears in vacancy emails and the send page; collapsed history preserves all
attempts, messages and checks. Inline errors receive focus. No new Google scope,
credential, encryption key, worker, inbox API or automatic sending is introduced.

Migration `outreach.0005` is required. MT-074 persistent connection was confirmed
working by the user; individual candidate-message receipt was not separately
confirmed. Existing Gmail/mail-preparation regressions plus new recovery and
migration-preservation focused tests pass (`55 passed`). Full
`uv run python scripts/check.py` passed: 806 tests (19 new recovery cases),
Django/system/deployment/static, migration drift, Ruff and dependency checks.
Installed-patch browser acceptance remains pending. See `docs/gmail_setup.md`.
Bulk sending remains the next separate email milestone.
