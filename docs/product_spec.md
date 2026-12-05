# Product Specification

## Product statement

AI Candidate Matcher helps a small recruitment agency or employer rediscover suitable people inside a candidate pool it already lawfully controls.

The core promise is:

> Give the application a vacancy and a set of lawfully held CVs. Receive an
> explainable ranked shortlist, then review the exceptions and make the final
> human decision.

The product is an AI shortlist engine and recruiter review workspace, not a full
ATS. `docs/product_direction_plan.md` records the approved post-manual-review
direction and staged implementation sequence.

The intended experience is AI-first and low-interaction. The recruiter provides
the vacancy and CVs; the application performs repetitive extraction, matching,
evidence linking, ranking, and exception detection in bulk; the recruiter
reviews exceptions and makes final decisions. A required field, click, approval,
or repeated review needs a concrete reliability, privacy, or human-decision
reason.

## Target users

### Primary

Small recruitment agencies with CVs stored in folders, spreadsheets, email exports, or a basic ATS.

### Secondary

Small and medium employers recruiting directly from their own historical applicant pool.

The managed SaaS supports several isolated organizations. Agency organizations
may associate vacancies with optional client companies. Platform owners provision
organizations and first administrators; they do not automatically enter tenant
workspaces or see recruitment content.

## Problem

Recruiters often accumulate many previous applicants but rely on filenames, memory, basic keyword searches, or manual CV review when a new vacancy arrives. Good candidates become difficult to rediscover, and repeated screening consumes time.

## MVP user journey

1. A platform owner provisions the organization and its first administrator.
2. The administrator signs in and can immediately add candidates or create a
   vacancy; no separate recruiter account or settings setup is required.
3. Teammate accounts, hiring clients, and organization settings remain optional
   setup actions that can be completed when needed.
4. A recruiter selects an optional hiring client, enters a vacancy title, and
   either pastes the job description or uploads one validated PDF, DOCX, or TXT
   vacancy document. The application creates the draft and runs AI requirement
   extraction through one primary action.
5. The recruiter reviews a compact requirements summary, corrects exceptions,
   and explicitly confirms/opens the vacancy. Manual draft creation and retry
   remain available when AI is unavailable.
6. The recruiter continues directly to upload the CVs received for that vacancy.
   CVs are the only required recruiter input: the intake derives a plain source
   label, current-vacancy contact scope, and policy retention dates while
   preserving the original vacancy, batch, and file provenance. Confirmed
   candidates remain reusable within the organization.
7. Vacancy pages and matching include only candidates explicitly associated with
   that vacancy; the wider organization pool remains a separate destination.
8. Deterministic rules remove associated candidates who fail explicit hard constraints.
9. The application ranks the remaining candidates for that vacancy.
10. AI creates evidence-based assessments and highlights exceptions.
11. The recruiter sees the ranked shortlist, matching qualifications, gaps,
   uncertainties, and source evidence.
12. The recruiter may deliberately add an existing organization candidate to
    the vacancy; the system never silently reuses candidates across hiring clients.
13. The recruiter approves, rejects, or marks a candidate for later review.
14. Recording an approval can prepare an editable outreach email after currentness
    and contact-permission checks pass.
15. The recruiter reviews the exact recipient, subject, and body, then explicitly
    opens it in their email app or uses a secondary copy/export action.

## MVP capabilities

- Secure recruiter login.
- Managed multi-organization hosting with strictly isolated tenant workspaces.
- Explicit platform-owner provisioning of organizations and first administrators
  without implicit candidate-data access.
- Platform-owner accounts are blocked from membership in real client
  organizations; internal/demo use through a non-platform test account and
  exceptional documented technical access remain separate concerns.
- Organization-administrator recruiter management and multi-workspace switching.
- Organization administrators can also perform ordinary recruiter work; separate
  recruiter accounts are for teammates who should not manage settings.
- Optional client companies for agency use.
- Organization-administrator client-company settings with reversible
  deactivation; recruiters can assign active clients while creating or editing
  vacancies, and existing inactive-client relationships remain historical.
- Vacancy-centric CV intake with original application and batch provenance.
- Reusable organization-level candidate profiles with explicit candidate-to-
  vacancy consideration history.
- A vacancy view centered on its associated candidates, with a separate
  organization candidate-pool destination. Deliberate pool-to-vacancy addition
  is a separate recruiter-controlled action that rechecks active status,
  tenant ownership, recorded processing reason, consent where required, and
  **Future roles allowed** permission.
- Primary CV-first candidate creation for one or several documents, reviewed
  local identity proposals, shared provenance, exact CSV-to-CV mapping, and
  explicit selected-row creation.
- Lightweight manual quick-add with an optional CV in the same action.
- Explicit batch confirmation of only clean evidence-validated profile drafts,
  with included/excluded review and individual profile approval history.
- Vacancy intake without a visible shared-details form: source/provenance is
  recorded automatically, application contact is limited to the current
  vacancy, lawful basis and retention inherit organization-approved policy, and
  exceptions remain inspectable and editable later.
- Generic talent-pool imports retain plain-language source/privacy controls with
  safe not-recorded defaults and explicit outreach-permission enforcement.
- Candidate-pool and vacancy CV upload use the same compact page. A vacancy may
  be selected from the general page; when selected, vacancy source, application-
  only contact, and organization policy replace the pool controls automatically.
  The routine CV flow does not expose CSV-to-CV mapping or per-upload retention
  exceptions.
- After candidate creation, that intake page shows live profile-extraction
  progress, collapsed results and exceptions, retry access, and batch
  confirmation. Operational job pages remain available but are not part of the
  routine recruiter path. Extraction may be automatic; publishing extracted
  profile facts still requires an explicit recruiter confirmation.
- Audited recruiter correction of candidate/source records and immutable
  evidence-validated profile correction versions. Conflicting trusted candidate
  and CV-profile locations block individual and batch confirmation until resolved.
- Hardened PDF and DOCX CV upload, safe text extraction, and authorized private
  attachment delivery.
- Vacancy creation from pasted text or one validated PDF/DOCX/TXT document.
- One primary create-and-analyze action with compact AI-filled requirement review,
  manual/retry fallback, explicit confirmation/opening, and direct continuation
  to vacancy-scoped CV intake.
- Equivalent vacancy source text reuses one organization-scoped,
  policy-versioned normalized extraction; an explicit source title takes
  precedence over a temporary form title, and source format alone cannot change
  the review result. Course topics and awarded credentials are not applicant
  skills or certification requirements. Redundant programme-role and
  no-experience ambiguity messages are suppressed when the source resolves them.
- Recruiter confirmation of extracted vacancy requirements.
- Hard filters for explicit requirements.
- Candidate-to-vacancy shortlist.
- Deterministic filtering and shortlist generation over active candidates
  explicitly associated with the selected vacancy only.
- Structured AI match assessment with evidence, gaps, and uncertainty.
- A concise ranked shortlist as the central vacancy result.
- Traffic-light display derived from a numeric score.
- Human review queue.
- One editable outreach composer with the exact recorded recipient, subject,
  body, and compact contact status.
- Open-in-email-app, copy, and export handoffs, plus the separately approved
  MT-074 explicit individual Gmail send flow; no automatic sending.
- AI token, cost, latency, retry, and failure tracking when available.
- Audit history for imports, assessments, reviews, and draft approval.
- Tenant-scoped retention/deletion review, minimized privacy events, and
  deleted-record integrity checks.
- Organization-admin retention policies with dependency-aware previews, legal
  holds/exceptions, safe cleanup of abandoned operational bundles, and staged
  organization suspension, recovery, and content-free tombstoning.
- A candidate-level inactive-talent-pool default of 24 months from meaningful
  activity, with a shorter 12-month organization option, 30-day expiry warning,
  deletion-request handling, and no silent clock reset from profile views or AI
  background work. This is approved direction pending `RET-001` implementation.
- Client onboarding terms covering processing roles, operator/support access,
  subprocessors, retention, deletion, export, and termination, subject to
  qualified legal review.
- Django admin for operational management.
- Documented PostgreSQL/Gunicorn/Nginx deployment, separately supervised durable
  worker and retention timer, content-free health endpoints, production runtime
  checks, and paired database/private-media recovery guidance.

## Non-goals for the MVP

- Searching the open internet for candidates.
- LinkedIn or arbitrary website scraping.
- Buying or providing a proprietary candidate database.
- Automatic candidate rejection.
- Automatic email or platform messaging.
- Ranking based on age, gender, ethnicity, religion, disability, family status, photographs, or other protected/sensitive characteristics.
- Full ATS replacement.
- Multi-tenant SaaS billing and subscriptions.
- Public signup, self-service organization creation, or automatic email invitations.
- Silent or automatic candidate reuse across vacancies or hiring clients.
- Mobile application or Windows executable.
- Automated legal compliance certification.

## Matching principles

- Explicit rules run before AI to reduce cost and make hard constraints understandable.
- Deterministic skill matching uses a small controlled alias vocabulary while
  retaining the original vacancy and candidate wording as inspectable evidence.
  Unrecognized terms remain distinct; unrestricted substring matching is not used.
- AI assessments are decision support, not employment decisions.
- Every substantive positive or negative conclusion must point to candidate or vacancy evidence.
- Missing information is reported as unknown, not treated as proof that a candidate lacks a skill.
- Recruiters can inspect and override every assessment.
- Review defaults to changed evidence and exceptions while keeping every latest
  assessment and its immutable version history individually inspectable.
- Approve, reject, and revisit are explicit individual recruiter actions with
  notes, actor, timestamp, and immutable correction history. Approval may prepare
  an email draft after safety checks, but it never contacts the candidate.
- Model prompts exclude protected characteristics and irrelevant personal data.
- A confirmed candidate profile is reusable across vacancies. High-volume intake
  and assessment should use resumable background batches and exception-focused
  review rather than forcing repetitive per-candidate setup, while employment
  decisions remain explicit individual recruiter actions.
- Bulk CV intake proposes candidate identity locally, keeps uncertain fields and
  possible duplicates visible, and never asks AI to determine identity, lawful
  basis, consent, or contact permission. Only explicitly selected reviewed rows
  create candidates; accepted CVs may then enter the existing background AI
  profile-draft workflow.
- Candidate intake displays **Reason for storing data**, **Consent**, **Allowed
  contact**, and **Delete or review on** while preserving controlled internal
  values. Consent never defaults to Given. Rediscovery outreach requires Future
  roles allowed, a recorded reason for every source, and Given consent whenever
  consent is the selected reason.
- CSV-assisted CV intake joins rows only by an exact `cv_filename` supplied by
  the recruiter. Missing, repeated, and conflicting mappings remain unresolved;
  candidate names are never used as a fuzzy join key.
- A batch confirmation action may confirm only saved drafts whose evidence
  already passed deterministic grounding and which have no ambiguity,
  sensitive-content, changed-source, identity/duplicate, or lifecycle exception.
  Every confirmed version records its own human actor and timestamp and remains
  individually inspectable. This is profile confirmation only, never a final
  candidate decision or outreach approval.
- Repeating the same batch must reuse the existing operational job and saved
  per-candidate results. Interrupted targets must be reclaimable, one candidate's
  failure must not block the rest, and safe status must expose exceptions without
  copying CV, prompt, response, contact, or decision content.
- Retention expiry is a review signal, not an automatic purge. Candidate deletion
  first freezes the record, and permanent erasure requires a separate,
  individually inspectable administrator action.
- Audit views expose only the minimum identifiers and operational metadata needed
  for accountability; they do not duplicate CV, contact, prompt, response,
  recruiter-note, or outreach content.
- AI usage reporting is organization-administrator-only, tenant-scoped, and
  aggregate. It distinguishes unavailable provider metadata from zero, never
  estimates missing token/cost/latency/retry values, and does not expose
  per-request or private recruitment content.
- Full organization privacy/audit reporting is administrator-only. Recruiters
  retain the task-specific processing state and candidate context required by
  their ordinary workflows, but cannot inspect organization-wide retention,
  actor-history, model, cost, or failure reports.
- Client companies are optional organization-owned hiring-customer references,
  not tenants, candidate owners, memberships, or login accounts. Direct
  employers need none. Only active same-organization clients can be newly
  assigned to a vacancy; deactivation does not erase an existing relationship.
- Candidates belong to the organization rather than a hiring client or one
  permanent role. Reuse for another vacancy requires an explicit recruiter
  action and preserves the original vacancy, client, batch, and source context.
- Platform ownership, Django staff status, and Django superuser status do not
  grant organization content access. Every tenant workspace still requires an
  explicit active membership.
- Disabling a membership removes only that organization's access. A shared user
  account and its memberships in other organizations remain active.

## Core structured outputs

### Vacancy requirements

- Title and summary.
- Must-have skills.
- Nice-to-have skills.
- Minimum experience where explicitly stated.
- Location and remote expectations.
- Languages.
- Education or certification requirements.
- Employment type.
- Explicit hard constraints.
- Ambiguities requiring recruiter confirmation.
- Controlled target role family and seniority, each grounded in explicit source
  title evidence or left not determined. Routine review omits both controls when
  neither value is meaningful.

### Candidate profile

- Skills and evidence.
- Employment history.
- Relevant experience summary.
- Location and work-mode preference when supplied.
- Languages.
- Education and certifications.
- Availability when supplied.
- Missing or ambiguous information.
- Controlled likely role family and seniority, each grounded in explicit CV
  title evidence or left not determined.

Role and seniority do not change hard eligibility or the numeric skill score.
They order candidates only when skill scores are equal, with missing information
shown as **Needs verification** rather than treated as failure.

### Match assessment

- Score from 0 to 100.
- Traffic-light band.
- Matching requirements with evidence.
- Gaps.
- Uncertainties.
- Concise recommendation for recruiter review.
- Model and request metadata.

## MVP success test

Using an anonymized or synthetic set of at least 20 candidates and 3 vacancies, a recruiter must be able to:

1. Import candidates without developer assistance.
2. Create and confirm a vacancy.
3. Generate a shortlist.
4. Understand why each candidate was ranked.
5. Correct a mistaken requirement or assessment.
6. Approve a candidate and produce an editable outreach draft.
7. Complete the workflow without any message being sent automatically.

`EVAL-001` supplies the reproducible baseline for this test: 20 entirely
synthetic candidates with private generated CVs and grounded confirmed profiles,
3 synthetic vacancies, frozen deterministic top-five results, and a complete
0–3 relevance judgment matrix. The dataset is isolated from real recruitment
records, permits no contact, and makes no AI request merely by being installed.

`EVAL-002` measures deterministic and AI-assisted ordering separately at cutoff
5 using graded nDCG, relevant-result precision, expected-top overlap, and honest
assessment coverage. It never blends deterministic and AI scores. Incomplete or
stale AI coverage is unavailable rather than treated as zero or a partial
quality result, and running the measurement makes no provider request or hiring
decision.

`EVAL-003` reviews current stored AI assessment explanations separately from
ranking quality. It requires exact application-owned requirement/evidence
snapshots and complete requirement coverage, flags explicit protected or
sensitive attribute terminology and high-confidence unsupported measured or
quoted claims, and highlights match citations that require human inspection.
Incomplete assessment coverage is unavailable, never a passing result. The
review makes no AI request, changes no assessment or score, and cannot approve,
reject, rank, contact, or generate outreach for a candidate.

`DEMO-001` turns the same frozen synthetic baseline into a reproducible product
walkthrough without a provider key. It demonstrates confirmed-profile reuse,
inspectable deterministic ranking, compact exception-focused review, individual
human decisions, and a separate outreach draft. The synthetic source remains
contact-restricted, so final outreach approval and manual use are visibly blocked
and nothing can be sent. Deterministic fixture responses demonstrate workflow
state only and are not presented as live-model quality evidence.

## Validation gate

Before positioning this as a SaaS, interview 3–5 agencies. Proceed toward a hosted product only if at least two want to test the workflow and at least one can provide anonymized sample data or a realistic schema.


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
