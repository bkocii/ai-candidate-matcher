# Project State

## Project

AI Candidate Matcher

Version: `0.1.0.dev0`

## Goal

Build an AI-assisted candidate rediscovery and shortlisting application for small recruitment agencies and employers, using an organization-controlled candidate pool and mandatory human review.

## Current milestone

Sprint 7 — Evaluation and showcase release — is in progress after the completed
`EVAL-001` synthetic baseline, `EVAL-002` ranking measurement, and `EVAL-003`
explanation review, and `DEMO-001` reproducible showcase.

Status: the user-approved corrective `INTAKE-001` task, `EVAL-001`, and
`EVAL-002`, `EVAL-003`, and `DEMO-001` are complete after `PROD-005`. The user
approved a pre-release
functionality pass before styling/positioning; `DEF-001` is complete and the
CV-first `CR-004` workflow, plain-language `CR-005` privacy/source pass, and
dependency-aware `CR-002` lifecycle controls and in-app `CR-003` client-company
management are complete. `CR-001` managed multi-organization provisioning and
membership administration is also complete. All approved manual-review
corrections are implemented and no finding remains marked Open. The user
confirmed the final MT-003-V02 candidate action-bar batch on 2026-09-21; the
manual-review correction pass is closed, with the complete local quality gate
remaining user-run under the agreed low-output workflow. `DIR-001` now records
the focused product direction in `docs/product_direction_plan.md`. `DEMO-002` is
deferred until the revised core workflow reaches an approved positioning
checkpoint. `FLOW-001`, `VAC-001`, `FLOW-002`, and `FLOW-003` behavior,
acceptance criteria, and implementation are complete; `MATCH-005` and
`MATCH-006` and `REV-003` are also complete and `OUT-003` is next. Track each finding's separate
implementation/browser-test state in `docs/manual_testing_review.md`.

`DIR-002` is also complete as a documentation decision. It records an AI-first,
minimum-effort recruiter experience plus the approved client-readiness
refinements for platform-owner access, client agreements, and long-gap candidate
retention.

`FLOW-001` was completed on 2026-09-22. The routine vacancy path requires only
CV upload, removes the visible shared-details step, records vacancy/batch/file
provenance automatically, and uses **This
vacancy only** contact scope. Receiving a CV for a vacancy permits contact about
that application but never records consent or future-role permission. Lawful
basis comes from an organization-approved policy rather than AI or repeated
recruiter entry; review dates remain blank until `RET-001` defines the approved
meaningful-activity calculation, and exceptions remain editable later. Reusable
organization candidates remain separate from their
vacancy-specific consideration/history, and ambiguous identity matches are not
silently merged. Exact documents and unambiguous active identities can be
reused without duplicating the candidate; generic pool intake retains advanced
privacy controls. Candidate review dates remain blank until `RET-001` supplies
the approved meaningful-activity calculation.

`VAC-001` was completed on 2026-09-23. Vacancy creation accepts exactly one
pasted source or validated PDF/DOCX/UTF-8 TXT upload. Hardened bounded document
validation extracts text, stores safe filename/content-type/SHA-256 provenance,
and retains no raw vacancy file. **Analyze vacancy with AI** creates one draft
and runs existing AI extraction; failure preserves that manual draft for retry.
Compact review keeps matching essentials, eligibility, less-common details, AI
uncertainties, and original input on one consistent-width page, and uses **Save
vacancy and add candidates** to confirm/open atomically before redirecting to
vacancy-scoped intake.
Provider-free focused vacancy/document verification passes with 94 tests.

The first `VAC-001` browser review exposed two follow-up corrections, completed
on 2026-09-23. The compact review now edits matching essentials and selects
structured eligibility rules directly; one **Save vacancy and add candidates** submit
saves them, confirms/opens, and continues to intake. The full editor remains an
advanced fallback. AI-extracted **Professional Python development experience**
is deterministically normalized to atomic **Python**. Matching policy v5 applies
that exact controlled alias to existing records, so confirmed candidate
**Python** evidence passes without fuzzy matching.

The 2026-09-27 vacancy-edit follow-up removes the duplicate routine/advanced
review choice. Matching essentials and less-common requirements are now edited
on one compact page; only custom eligibility-rule management remains advanced.
Confirming corrected requirements on an already-open vacancy no longer attempts
an invalid second open: it keeps the vacancy open and refreshes its shortlist.

The 2026-10-02 browser follow-up removes the remaining routine branches. The
create page has only **Analyze vacancy with AI** and Cancel; AI failure opens the
same editable review instead of the full draft editor. Review has one final
action—**Save vacancy and add candidates** for a new vacancy, or **Save vacancy
changes** for a correction—and no duplicate advanced-editor link. Review
sections, vacancy creation, and password change now align to the wider page grid.

The candidate-profile navigation follow-up adds the missing confirmation path
to the vacancy workspace. Each linked candidate now shows its latest matching-
profile state with a direct **Review and confirm profile**, **Confirmed profile**,
or **Prepare profile** action. This restores the required human confirmation
step before evidence-backed AI assessment without adding another workflow page.

`FLOW-002` was completed on 2026-09-24. Vacancy detail, vacancy candidate views,
deterministic eligibility evaluation, and shortlist generation now use only
active candidates explicitly associated with the vacancy. The reusable
organization candidate pool remains separately accessible and is not silently
included. Historical shortlists remain discoverable, while input-signature v2
marks earlier organization-wide results stale. Deliberate pool-to-vacancy reuse
was reserved for `FLOW-003`. Focused verification passes with 173 tests.

`FLOW-003` was completed on 2026-09-25. Open vacancies provide a separate
searchable **Add from candidate pool** page with bulk selection. The server
rechecks tenant ownership, active status, duplicate vacancy association, a
recorded processing reason, consent where required, and **Future roles allowed**
before adding anything. A pool-reuse consideration records the vacancy, original
permitted source, recruiter, timestamp, and **This vacancy only** scope without
duplicating candidate or source data. Previous shortlist history remains visible
and becomes stale after an accepted addition; regeneration remains explicit.
Focused candidate, vacancy, matching, review, privacy, and outreach verification
passes with 135 tests.

`MATCH-005` was completed on 2026-09-25. Candidate profiles and vacancy
requirements now store a controlled role family and seniority with exact source
evidence. Unsupported or absent values remain **Not determined / Needs
verification**. Shortlist policy v6 keeps the 0–100 skill score and deterministic
eligibility unchanged, using role then seniority only to order equal skill
scores. Input signatures v3 make older runs stale. The frozen synthetic ranking
evaluation remains unchanged when the new signals are unknown; dedicated tests
cover grounded extraction, equal-score ordering, and evidence snapshots.

`MATCH-006` was completed on 2026-09-26. Confirming all ready profiles from a
vacancy-scoped intake now generates one deterministic shortlist and returns to
the vacancy. Individual profile confirmation also refreshes associated open
vacancies. Vacancy detail is the routine ranked result and shows skill score,
role/seniority signals, eligibility, AI-assessment status, and one **Review
candidate** action. Stale results expose **Update shortlist**; excluded
candidates, score evidence, and immutable history remain available under
disclosures. Whole-shortlist AI assessment remains explicit, and the flow makes
no automatic rejection, outreach, or hiring decision.

Focused vacancy-intake, central-shortlist, filtering, staleness, and vacancy-flow
verification passes with `130 passed`; Django system checks, migration-drift,
focused Ruff linting, and focused formatting checks also pass.

`REV-003` was completed on 2026-09-26 without a migration. The review queue now
defaults to actionable exceptions derived from latest draft-profile ambiguity or
conflict, changed inputs, unknown eligibility facts, role/seniority verification,
and AI gaps or uncertainties. Routine pending decisions and completed reviews
have separate tabs. Each row has one **Review candidate** action, evidence stays
collapsed, blank approval notes use a visible standard audit statement, and
reject/revisit require a reason. A saved decision opens the next eligible
candidate or returns to the vacancy when review is complete. No bulk or AI-made
decision was introduced.

Focused review, decision, outreach, and demo regression coverage passes with
`52 passed`; Django system checks, migration-drift, focused Ruff linting, and
focused formatting checks also pass.

The user approved `OUT-003` email purposes on 2026-09-26: optional approved
outreach, revisit/status update, and respectful rejection. Internal decision
notes must never be copied into prompts or candidate emails. Optional
candidate-facing guidance must be separate. Permission/currentness checks,
editing, exact-draft approval, explicit recruiter action, and no automatic send
remain required.

`OUT-003` was completed on 2026-09-26 without a migration. The latest current
approved, revisit, or rejected decision can now explicitly prepare a purpose-
specific email. Revisit drafts may include an optional follow-up date, and all
three purposes accept separate optional candidate-facing guidance. Internal
decision notes, scores, ranking, gaps, and candidate identity/contact data are
not copied into the AI prompt. Existing permission/currentness checks, editable
immutable versions, exact-draft approval, audited manual use, and no automatic
send remain unchanged. Focused outreach, workflow, and decision coverage passes
with `43 passed`.

## Decisions made

- The first product is recruiter-side candidate search, not job search for candidates.
- The product is an AI shortlist engine and recruiter review workspace, not a
  full ATS.
- The MVP searches candidates supplied or controlled by the organization.
- The product does not scrape LinkedIn or arbitrary websites.
- The managed deployment supports several strictly isolated organizations and
  multiple recruiter accounts per organization.
- Platform ownership is separate from Django staff/superuser state and tenant
  membership; it never grants implicit recruitment-data access.
- Platform owners provision organizations and first administrators. Organization
  administrators manage recruiters, and shared accounts can switch active
  workspaces without one membership change affecting another.
- Platform-only pages use the product logo as Home and omit duplicate
  **Organizations**/**Platform** links. A distinct **Platform** return link remains
  available when a platform owner is inside an explicitly assigned internal or
  demo workspace.
- Administrator lookup rejects an account that already has a membership in the
  organization before showing the grant confirmation. Duplicate submissions show
  the service validation error, and the form links directly to **All
  organizations**.
- Recruiter lookup and duplicate submission use the same visible membership
  validation instead of silently returning to the form.
- Administrator, recruiter, and hiring-client forms share a full-width
  management layout aligned to the page heading; their responsive stacking is
  unchanged.
- Before real client onboarding, platform-owner accounts must be prevented from
  receiving normal membership in a client organization. Routine testing uses a
  separate internal/demo organization and non-platform account; exceptional
  technical access is documented rather than treated as tenant membership.
- Recruiter effort should be minimized: AI/background work performs repetitive
  extraction, matching, evidence linking, ranking, and exception detection in
  bulk, while recruiters review exceptions and retain final decisions.
- Existing staged retention remains the base. `RET-001` will add a 24-month
  inactive-candidate default from meaningful activity, optional shorter
  12-month policy, 30-day warning, and deletion/offboarding rules without resets
  from passive views or AI jobs.
- Real client onboarding requires service and data-processing terms covering
  operator access, subprocessors, retention/deletion, export, and termination,
  with final legal review outside the application implementation.
- Agency deployments can associate vacancies with optional client companies.
- Routine intake should be vacancy-centric while candidates and confirmed
  profiles remain reusable organization-owned records. Cross-vacancy or cross-
  client reuse is always an explicit recruiter action with preserved provenance.
- Routine vacancy intake requires only CVs. Source, vacancy context, current-
  application contact scope, and policy retention are recorded automatically;
  consent and future-role permission are never inferred from receiving a CV.
- The default client delivery is a platform-operated hosted web application;
  clients do not need their own domain or server.
- Organization-level BYOK is planned as an optional override of the existing
  platform AI configuration, not as a per-recruiter key or billing system.
- Deterministic filtering precedes AI assessment.
- Deterministic skill matching uses a small controlled alias policy, preserves
  original source wording/evidence, and never uses unrestricted substring
  matching.
- AI provides evidence-based decision support and never makes the final hiring decision.
- Outreach uses an editable email composer with audited open-in-email-app,
  copy, and export actions. The separately approved MT-074 adds explicit
  individual Gmail sending; automatic sending remains excluded.
- The app is a separate repository from Python AI Toolkit.
- The app pins `python-ai-toolkit[django]==1.0.0` initially.
- Toolkit improvement candidates are recorded and reproduced before any toolkit change.
- Confirmed candidate profiles are reusable across vacancies and should be
  re-extracted only for a new or corrected CV/profile.
- Later recruiter UX must replace repetitive high-volume actions with
  exception-focused review and resumable background batches while keeping final
  approve/reject/revisit decisions individual and human-controlled.
- Bulk CV candidate creation uses reviewed local identity proposals and shared
  recruiter-supplied provenance. AI may create later evidence-based profile
  drafts, but it does not determine identity, lawful basis, consent, or contact
  permission and never creates candidates without an explicit selected action.
- Candidate creation is CV-first for one or several documents. Optional CSV data
  maps only by exact `cv_filename`; quick-add can include one validated CV; and
  one explicit batch action confirms only clean evidence-validated profile drafts
  after showing included/excluded rows. Every confirmed profile retains its own
  actor/time record, while candidate decisions and outreach remain separate.
- Recruiter-facing candidate source fields use practical wording and never
  default consent or contact permission to approval. Rediscovery outreach needs
  a recorded reason, Future roles allowed, and Given consent when consent is the
  selected reason.
- Organization lifecycle cleanup is dry-run first and removes complete,
  policy-expired dependency bundles only. Current workflows, recruiter decisions,
  and finally approved/copied/exported outreach remain protected; legal holds
  and tenant-scoped exceptions block scheduled deletion.

## Implemented

### `FOUND-001 — Django repository foundation`

- Created a Django project with `config` settings, URL, WSGI, and ASGI modules.
- Selected Django `5.2.17` LTS for extended support and stability.
- Pinned `python-ai-toolkit[django]==1.0.0` as a published dependency.
- Added `python-dotenv==1.2.2` as an explicit application dependency.
- Added exact development dependencies for pytest, pytest-django, and Ruff.
- Added `uv.lock` for reproducible dependency resolution.
- Added environment-based baseline settings and a safe `.env.example`.
- Disabled toolkit file logging in the baseline configuration.
- Added tests for Django settings, toolkit version, public Django integration entry
  points, configuration validation without network access, and import isolation.
- Verified the toolkit imports from `.venv` site-packages and no local `ai` package
  exists in the application repository.

### `FOUND-002 — Accounts, organizations, memberships, and roles`

- Added a custom `accounts.User` model before domain migrations are established.
- Added `organizations.Organization` as the future data-isolation boundary.
- Added unique user/organization memberships with active state and database-
  constrained `admin` and `recruiter` roles.
- Kept organization roles separate from Django staff and superuser privileges.
- Registered users, organizations, and memberships in Django admin.
- Added initial migrations and model tests for roles, inactive membership,
  multi-organization membership, uniqueness, and invalid-role rejection.

### `FOUND-003 — Optional client companies and organization-scoped permissions`

- Added organization-owned client companies with optional website metadata,
  active state, and per-organization slug uniqueness.
- Added explicit organization and organization-owned queryset scoping through
  `visible_to()` and `for_organization()`.
- Added reusable checks for active organization membership, organization-admin
  capability, and organization-owned object access.
- Required active user, organization, and membership state for application
  access; Django staff and superuser flags do not implicitly bypass tenant scope.
- Registered client companies in Django admin and added cross-organization,
  inactive-state, role, object-access, and database-constraint tests.

### `FOUND-004 — Base templates, navigation, and minimal dashboard`

- Added responsive project-owned base, authentication, organization-selection,
  no-access, and dashboard templates with a small static CSS layer.
- Added Django login and POST-only logout routes with safe redirect settings.
- Added an authenticated-HTML response boundary that marks tenant and platform
  pages private and non-cacheable, preventing protected content from being
  restored from browser history after logout without changing static-asset or
  other non-HTML caching.
- Added a membership-aware dashboard entry point that redirects a single active
  organization or presents an explicit selection when several are available.
- Added an organization dashboard showing the active-client count and current
  membership role without introducing future candidate or vacancy features.
- Resolved organization dashboard access through `visible_to()` so inactive or
  cross-organization targets return `404` without disclosing tenant details.
- Kept Django admin navigation limited to Django staff, independently of the
  organization administrator role.

### `FOUND-005 — CI quality and secure environment configuration`

- Added strict environment parsing that rejects invalid boolean, integer, and
  runtime-mode values instead of silently weakening settings.
- Preserved a safe development-only secret fallback when `.env` contains a
  blank key, while requiring an explicit non-placeholder key in production.
- Made production fail closed for debug mode, missing or wildcard hosts,
  non-HTTPS trusted origins, disabled HTTPS redirect, and insecure cookies.
- Added explicit HSTS and trusted-proxy settings with safe operational guidance.
- Added one cross-platform `scripts/check.py` quality gate for Django checks,
  deployment checks, migration drift, tests, Ruff, and dependency compatibility.
- Added GitHub Actions CI on pull requests and `main` pushes for Python 3.11,
  3.12, 3.13, and 3.14 using locked dependencies and read-only repository access.

### `DATA-001 — Candidate, source/consent, and document models`

- Added organization-owned candidates with minimal identity/contact fields,
  lifecycle state, retention date, deletion timestamps, creator, and audit times.
- Added candidate-source records for provenance, lawful-basis assertion, consent
  status, contact permission, notes, source reference, and retention metadata.
- Added private candidate-document metadata with an opaque UUID storage path,
  original filename, document/content type, size, SHA-256, retention/deletion
  fields, and uploader attribution.
- Added organization-aware querysets for candidates and candidate-related rows,
  with active membership required for user-visible reads.
- Registered all three models in Django admin and added schema constraints for
  controlled lifecycle, source, consent, permission, and document-type values.
- Kept upload validation, document text extraction, and storage-byte deletion out
  of this task for their explicit later roadmap items.

### `DATA-002 — Vacancy and versioned vacancy-requirements models`

- Added organization-owned vacancies with draft/open/paused/closed lifecycle,
  recruiter attribution, and optional same-organization client companies.
- Preserved direct-employer mode by allowing vacancies without a client company;
  deleting a client retains its vacancies and clears only that optional link.
- Added organization-scoped vacancy and requirements querysets with active
  membership filtering and reusable object-permission compatibility.
- Added numbered requirements snapshots containing the source job description,
  schema version, provenance method, skills, experience, location/work mode,
  languages, education, certifications, employment type, explicit hard
  constraints, and recruiter-visible ambiguities.
- Added draft and recruiter-confirmed requirements states, confirmation actor and
  timestamp integrity, unique positive version numbers, and choice constraints.
- Kept draft requirements editable while making confirmed snapshots immutable;
  corrections to confirmed requirements must create a new version.
- Added Django admin support and kept vacancy entry forms and AI extraction in
  their explicit later roadmap tasks.

### `DATA-003 — Manual candidate entry and CSV import`

- Added recruiter-facing, organization-scoped candidate lists and manual entry.
- Manual entry creates candidate identity and provenance/permission metadata in
  one transaction and reports stable-identifier duplicates without overwriting.
- Added a downloadable CSV template and documented the required/optional columns.
- Added UTF-8, comma-separated CSV parsing with 2 MB and 2,000-row limits,
  header/schema checks, field validation, and pre-write file-structure validation.
- Added per-row created, duplicate, and invalid results while allowing independent
  valid rows to succeed.
- Scoped duplicate detection to the organization using case-insensitive email,
  normalized phone digits, and exact source references; names are not treated as
  identity.
- Repeated membership authorization at both view and intake-service boundaries,
  and added candidate navigation plus an active-candidate dashboard count.

### `DATA-004 — Private CV upload and safe text extraction`

- Added organization-scoped candidate detail and CV upload screens for existing
  candidates, with authorization repeated at the view and document-service layers.
- Accepted only PDF and DOCX CV files up to 10 MB after filename, extension,
  declared content type, and binary/package signature validation.
- Added bounded PDF parsing with encrypted-file, page-count, extracted-text, and
  textless/scanned-document rejection.
- Added bounded DOCX parsing with package structure, entry count, individual and
  total expanded size, compression ratio, internal path, encryption, corruption,
  and macro-content checks before text extraction.
- Stored successful documents under opaque private paths with normalized content
  type, byte size, SHA-256, extracted text, extraction status/timestamp, retention
  date, and uploader attribution.
- Added organization-local duplicate-document reporting through SHA-256 without
  revealing or blocking identical files belonging to another organization.
- Kept stored bytes and extracted CV text out of recruiter-facing HTML and added
  no file-delivery route at the `DATA-004` milestone; hardened private delivery
  was completed later in `PROD-001`.
- Added `pypdf==6.1.1` and `python-docx==1.2.0` as application dependencies. The
  toolkit loader hypothesis was evaluated as app-owned rather than a toolkit gap.

### `DATA-005 — Vacancy-description entry and recruiter-editable requirements`

- Added organization-scoped vacancy list, creation, detail, requirements-edit,
  confirmation, and correction-version routes.
- Added direct-employer vacancy entry and optional selection from active client
  companies belonging to the current organization.
- Created a first manual requirements draft atomically with every pasted vacancy
  description and redirected the recruiter directly into review.
- Added recruiter-friendly one-item-per-line fields for skills, languages,
  education, certifications, hard constraints, and ambiguities, with whitespace
  and case-insensitive duplicate normalization.
- Repeated organization membership checks at service boundaries for vacancy
  creation, requirements editing, confirmation, and correction-version creation.
- Made confirmation POST-only, required meaningful structured content, and
  recorded the confirming recruiter and timestamp.
- Preserved immutable confirmed history by copying the current confirmed snapshot
  into the next numbered draft rather than editing it in place.
- Added vacancy navigation, dashboard open-vacancy counts, synthetic manual test
  fixtures, and a detailed end-to-end testing guide.
- Corrected the completed intake workflow so successful CSV submissions bring
  the in-page report into view and recruiters can manage vacancy lifecycle through
  tenant-safe, POST-only, validated status transitions.
- Added confirmation-based deletion controls. Vacancy deletion closes and hides
  the vacancy while preserving its immutable requirements history and deletion
  actor/timestamp. Candidate deletion removes contact data, provenance rows,
  document metadata, stored CV bytes, and extracted text while retaining only a
  minimal organization-owned deletion tombstone.

### `MATCH-001 — Normalized skills and explicit hard-constraint rules`

- Added an organization-owned skill vocabulary with conservative Unicode,
  whitespace, and case normalization. Meaningful punctuation is preserved, so
  identifiers such as `C`, `C#`, and `C++` remain distinct.
- Added normalized requirement-skill links that retain must-have/nice-to-have
  importance, recruiter source wording, and ordering for each requirements
  version. Confirmation materializes the links, and a data migration backfills
  existing versions without rewriting their original JSON fields.
- Added candidate skill assertions with source wording, optional years of
  experience, inspectable evidence, and an optional source-document reference.
- Added typed hard-constraint rules for required skill, minimum experience,
  location, work mode, language, education, certification, and employment type.
- Constrained every rule to its valid operator and payload shape. Missing
  candidate facts always remain `unknown / keep for recruiter review`; they
  cannot be configured as an automatic failure.
- Kept protected and sensitive characteristics outside the rule-type vocabulary.
  Existing free-text hard-constraint notes are not silently interpreted as
  executable rules.
- Made confirmed requirement skill links and hard-constraint rules immutable.
  Correction drafts copy both normalized skills and typed rules into a new
  numbered version.
- Added organization-scoped querysets, service-layer authorization, Django admin
  support, database constraints, and candidate-deletion cleanup for skill evidence.
- Completed the non-admin workflow with a recruiter-facing typed-rule editor on
  draft requirements. Required-skill choices are limited to saved must-have
  skills; valid operators and `unknown / keep for recruiter review` behavior are
  automatic; edit and confirmation-delete actions repeat tenant and draft-state
  checks in the service layer.
- Revalidate typed rules whenever a draft's normalized skills change and again
  before confirmation. A save that would orphan a required-skill rule rolls back
  atomically, while confirmed rules remain visible and immutable.

### `MATCH-002 — Inspectable deterministic candidate filtering`

- Added a deterministic evaluation service that accepts only confirmed
  requirements and active same-organization candidates after repeating tenant
  authorization at the service boundary.
- Added explicit per-rule `pass`, `fail`, and `unknown` results containing the
  rule source wording, expected value, observed candidate fact, available
  evidence, and a recruiter-readable explanation.
- Aggregated candidate outcomes as passed when all rules pass, failed when any
  rule fails, and review when no rule fails but at least one fact is unknown.
  Unknown candidates remain eligible and are never silently rejected.
- Evaluated normalized skill evidence, evidence-backed minimum experience, and
  explicit candidate location without searching raw CV text. Partial or missing
  facts remain unknown; unsupported profile fields are not inferred.
- Added a recruiter-facing, version-labelled candidate filtering report with
  summary counts, paginated candidate results, tenant-safe candidate links, and
  no contact details or private CV text.
- Kept results computed on request and intentionally excluded ranking, shortlist
  bounds, persisted match runs, AI calls, and hiring decisions from this task.

### `MATCH-003 — Relevance scoring and bounded shortlist`

- Added persistent, organization-scoped match runs tied to one immutable
  confirmed requirements version, algorithm version, recruiter actor, generation
  time, shortlist limit, and evaluated/eligible population counts.
- Excluded every explicit hard-constraint failure before relevance scoring while
  preserving passed and needs-review candidates as eligible.
- Added a deterministic skill score from 0 to 100. Scoring algorithm v2 assigns
  two weight units to every must-have skill and one to every nice-to-have skill,
  then apportions exactly 100.00 points across all requirements. This keeps each
  individual must-have approximately twice as valuable as an individual
  nice-to-have regardless of the number of skills in either group.
- Treated missing candidate skill evidence as zero relevance points rather than
  proof of failure. Every skill row preserves requirement wording, recorded
  candidate wording, evidence, match state, and awarded/possible points.
- Ranked by score descending, then passed before needs-review only for equal
  scores, then stable candidate record ID. Names and protected characteristics
  do not influence the order.
- Bounded each persisted shortlist to 20 entries while recording the full
  evaluated and eligible counts and reporting how many eligible candidates fell
  outside the bound.
- Added POST-only generation, a recruiter-facing score explanation and shortlist
  report, latest-shortlist links, tenant isolation, database constraints, admin
  inspection, and version-labelled historical runs.
- Extended candidate deletion to remove persisted shortlist entries and skill
  evidence snapshots while retaining only non-identifying run-level counts.
- Kept AI requests, hiring decisions, candidate approval/rejection, and stale-run
  invalidation outside this task.

### `MATCH-004 — Stale-result invalidation`

- Added versioned SHA-256 signatures for the confirmed vacancy matching inputs
  and active candidate-pool facts used by deterministic filtering, scoring, and
  displayed evidence.
- Added an organization-authorized staleness service that compares saved input
  signatures with current inputs without exposing or duplicating candidate data.
- Marked runs stale after a newer confirmed requirements version, matching-input
  mutation, active candidate addition/removal, candidate deletion, location
  change, or skill/experience/evidence change.
- Kept unrelated contact, source, retention, and vacancy-lifecycle changes out of
  invalidation because they cannot affect the deterministic result.
- Added a clear current/stale result banner, reason-specific warnings, stale
  labels on latest-shortlist links, and recruiter-triggered regeneration that
  creates a new run while preserving old history.
- Treated pre-signature match runs as explicitly stale instead of incorrectly
  assuming they are current, and repeated tenant authorization in the staleness
  service.
- Kept all AI requests, assessment persistence, review decisions, and outreach
  outside this task.

### `DEF-001 — Canonical skill matching`

- Added a deliberately small, reviewable application-owned alias policy for
  unambiguous Python and Django developer/development wording.
- New candidate and vacancy skill links use canonical identities while retaining
  their original extracted or recruiter-entered labels and evidence.
- Hard filtering and shortlist scoring canonicalize both sides again at runtime,
  so existing confirmed records such as candidate `Python` versus vacancy
  `Python development` match without re-extraction or immutable-data rewriting.
- Existing duplicate aliases count at most once per canonical requirement;
  must-have remains authoritative over a duplicate nice-to-have entry.
- Unsafe near-matches such as `Java` and `JavaScript` remain distinct, and
  unknown terms receive no guessed substring or automatic AI match.
- Advanced the deterministic algorithm marker to v3 so earlier runs become
  inspectably stale and require explicit regeneration rather than silent edits.
- Added focused coverage for aliases, case/spacing/punctuation variation, new and
  saved-version behavior, source-label preservation, hard rules, shortlist
  scoring, and unsafe near-matches. No model or migration was required.

### `AI-001 — Application AI gateway`

- Added an application-owned `AIGateway` protocol and toolkit-neutral structured
  result, token-usage, and safe request-metadata contracts.
- Added a `ToolkitAIGateway` adapter backed only by the published Python AI
  Toolkit v1.0.0 Django integration and structured `AIClient.ask()` contract.
- Constructed the toolkit client lazily so Django startup, checks, migrations,
  deterministic matching, and ordinary tests require neither an API key nor a
  provider request.
- Translated toolkit configuration, provider, JSON, schema-validation, and
  generic failures into bounded application exceptions without carrying raw
  provider messages into normal application error handling.
- Returned validated application-owned Pydantic data and safe operational
  metadata while deliberately excluding toolkit raw and original responses.
- Added a configured gateway factory and constructor injection seam so later
  business-service tests can substitute a fake without monkeypatching views or
  using a live provider.
- Added provider-aware environment mapping for model, API key, embedding model,
  and bounded retry configuration while keeping toolkit file logging disabled.
- Kept vacancy extraction, candidate extraction, match assessment, persistence,
  UI, and live smoke requests in their later explicit roadmap tasks.

### `AI-002 — Structured vacancy-requirements extraction`

- Added a recruiter-triggered, POST-only **Extract with AI** action for editable
  requirements drafts using the preserved source-description snapshot.
- Added an application-owned, extra-forbidding Pydantic extraction schema with
  bounded text and list fields, controlled work-mode and employment-type values,
  non-negative bounded experience, unique list items, and disjoint must-have and
  nice-to-have skill groups.
- Added an untrusted-source prompt that requires explicit source grounding,
  leaves missing facts empty, null, or `unknown`, separates mandatory from
  preferred skills, and excludes protected or sensitive characteristics.
- Applied validated suggestions only after repeating tenant, vacancy, and draft
  authorization. Successful extraction marks the draft AI-assisted, preserves
  its source snapshot, synchronizes normalized skill links, and never confirms
  the version.
- Kept AI hard-constraint suggestions as non-executable recruiter notes. Typed
  deterministic rules still require deliberate recruiter creation in the draft
  editor and retain fixed unknown-fact behavior.
- Prevented a response from overwriting a draft that changed during the provider
  request. Provider, schema, configuration, authorization, deleted-vacancy, and
  concurrent-edit failures leave the draft unchanged and expose only bounded
  recruiter-facing messages.
- Deferred request metadata and failure persistence to `AI-005`; the safe metadata
  was returned by the service but not stored by this task. No candidate data,
  candidate extraction, match assessment, or live ordinary test request was added.

### `AI-003 — Structured candidate-profile extraction`

- Added a recruiter-triggered, POST-only extraction action for successfully
  parsed CV documents and a separate tenant-safe profile review page.
- Added an application-owned, extra-forbidding Pydantic schema with bounded
  employment history, skills, location, work mode, languages, education,
  certifications, employment preferences, availability, and ambiguities.
- Removed the candidate name, contact values, generic emails, phone numbers,
  URLs, contact-labelled lines, and protected/sensitive prefixed lines before
  building the untrusted-CV prompt. The prompt requests no hiring recommendation.
- Required exact source evidence for every returned fact and independently
  verified each excerpt against the redacted source before saving anything.
  Presentation-only Unicode quote, dash, bullet, and line-wrap differences are
  normalized without accepting paraphrases or changing meaningful skill
  punctuation. Missing facts remain unknown and unsupported output is rejected.
- Added immutable, numbered `CandidateProfile` snapshots tied to one source
  document and its document/text hashes. Successful extraction creates only a
  draft; provider, schema, authorization, deletion, oversized-input, and source-
  change failures create no profile and expose bounded messages.
- Added a separate recruiter confirmation action. Only the latest confirmed
  profile is matching input, older drafts cannot supersede it, and confirmed
  snapshots cannot be changed in place.
- Published confirmed profile skills as inspectable candidate-skill evidence
  linked to the source profile and document while preserving recruiter/manual
  assertions and replacing only earlier AI-published assertions for that source.
- Extended deterministic rule evaluation to grounded confirmed profile facts.
  Non-matching or absent facts remain unknown and eligible for review rather than
  becoming inferred failures.
- Added confirmed profile content to privacy-preserving candidate input
  signatures. Draft extraction leaves historical shortlists current; confirmation
  makes affected runs stale without rewriting them.
- Extended candidate deletion so the source-document cascade removes profile
  versions and their AI-published skills. Raw CV text, prompts, contact values,
  provider output, match assessments, and AI request metadata are not displayed
  or persisted by this task.

#### Corrective evidence-grounding and skill-completeness pass — 2026-08-15

- Preserved the strict exact-excerpt and fact-to-excerpt checks after live
  schema-valid responses paraphrased evidence or attached a skill to an excerpt
  that did not name it.
- Added exactly one application-owned correction request only for this grounding
  failure. It reuses the redacted source, supplies privacy-safe schema locations,
  excludes the failed provider output, and requires a complete replacement.
- The replacement must pass the unchanged deterministic validator. A second
  failure makes no third request, reports only bounded areas such as `skill item
  1`, and creates no profile or published skill.
- Recorded the failed first request and correction request as separate safe usage
  events. No toolkit source/API, database model, migration, confirmation rule, or
  matching behavior changed.
- Strengthened skill completeness so the structured request scans profile and
  experience narrative as well as a Skills heading. Distinct explicit facts such
  as `pytest` and `Automated testing` are requested separately; a tool does not
  imply an unnamed method, and every returned skill still requires exact source
  evidence before it can be confirmed and published.

### `AI-004 — Structured evidence-based match assessments`

- Added a recruiter-triggered, POST-only assessment action to each candidate on
  a current deterministic shortlist. One explicit request assesses one candidate,
  isolating failures and avoiding a blocking 20-candidate batch before background
  processing is introduced.
- Required the shortlist's exact current confirmed requirements version, an
  active same-organization candidate, a current confirmed candidate profile, and
  a non-stale match run before any provider request.
- Built a bounded minimized context from confirmed requirement wording,
  application-owned candidate evidence, source/schema versions, and the saved
  deterministic outcome. Candidate identity, contact details, raw CV text,
  vacancy identity, prompts, and raw provider output are not persisted or shown.
- Added an extra-forbidding structured schema containing an independent 0–100 AI
  score, a complete per-requirement outcome, opaque candidate-evidence references,
  an evidence-based summary, and recruiter review focus. Every confirmed
  requirement must appear exactly once; matches and gaps require supplied
  evidence, while absent support must remain uncertain.
- Resolved opaque model references back to application-owned vacancy and candidate
  evidence before persistence, so provider output cannot invent or rewrite the
  displayed source evidence. Unknown IDs, incomplete requirement coverage,
  decision language, and oversized context save nothing.
- Added immutable numbered `MatchAssessment` snapshots linked to the exact
  `ShortlistEntry`, `VacancyRequirements`, and `CandidateProfile` versions. The
  application derives red/amber/green from the AI score; neither value changes
  deterministic eligibility, rank, score, or historical shortlist content.
- Rechecked the candidate profile and shortlist inputs under database locks after
  the provider returns. Concurrent confirmation or matching-input changes discard
  the completed output instead of attaching it to stale evidence.
- Added tenant-safe shortlist display of all assessment versions, evidence-linked
  matches, gaps, uncertainties, and recruiter review focus. No approve/reject,
  hiring recommendation, ranking change, contact action, review queue, or
  outreach workflow was introduced.
- Deferred safe request metadata and failure persistence to `AI-005`. Ordinary
  tests use injected fake gateways and make no live request.

### `AI-005 — Safe AI usage and failure persistence`

- Added the `audit` Django app and a tenant-scoped `AIUsageEvent` ledger for
  vacancy extraction, candidate-profile extraction, and match assessment.
- Created one pending event only after workflow authorization and source/input
  preconditions pass, but before configured gateway construction and the provider
  request. Invalid local actions that never attempt AI create no misleading usage.
- Persisted successful request ID, model, duration, retries, optional input/output/
  total tokens, optional estimated USD cost, actor, organization, workflow,
  generic target/result type and numeric IDs, schema version, and timestamps.
- Finalized successful usage in the same database transaction as the resulting
  requirements update, candidate-profile draft, or match assessment so the two
  records cannot disagree after an ordinary transactional failure.
- Recorded gateway failures using only allow-listed configuration, unavailable,
  invalid-response, or generic request codes. Application rejection after a
  completed response uses one bounded application-validation code and retains
  only the response's safe operational metadata. Provider messages, validation
  messages, exception text, prompts, raw responses, source text, CV text, names,
  and contact values have no ledger fields.
- Made completed events immutable, protected organization ownership, preserved
  non-identifying event history when an actor is deleted, added database status/
  result/failure consistency constraints, and exposed read-only Django admin
  inspection without adding recruiter-facing cost/failure reporting early.
- Added service, integration, tenant, privacy, immutability, deletion, and
  database-constraint tests. The existing AI workflow fake gateways remain fully
  provider-free; broader contract and opt-in live smoke coverage remains `AI-006`.

### `AI-006 — Fake gateway, contracts, and opt-in live smoke test`

- Added a reusable provider-free `FakeAIGateway` with deterministic safe
  metadata, static or dynamic structured responses, configured bounded failures,
  normalized call capture, and response-type mismatch detection.
- Replaced the separate vacancy, candidate-profile, and match-assessment request
  doubles with the shared fake while preserving each domain suite's specialized
  outputs and concurrency simulations.
- Centralized non-blank prompt and Pydantic response-type validation so the fake
  and `ToolkitAIGateway` enforce the same application input contract.
- Made `AIGateway` runtime-checkable and added shared contract tests that exercise
  fake and toolkit-backed adapters for normalized requests, validated result/
  metadata envelopes, absent raw-response exposure, and pre-call validation.
- Preserved adapter-specific coverage for lazy toolkit client construction,
  safe result translation, optional metadata, bounded exception translation,
  configured factory substitution, and non-toolkit programming failures.
- Added `live_tests/test_ai_gateway_live.py` outside ordinary pytest `testpaths`.
  It requires `RUN_LIVE_AI_SMOKE=1`, sends one tiny synthetic structured prompt,
  verifies safe metadata, uses no domain/database/private data, and remains
  potentially billable and deliberately manual.
- Documented the PowerShell live command and confirmed the test skips without
  the explicit switch. CI and `scripts/check.py` cannot collect the live test
  under the configured ordinary `tests` path.
- No toolkit defect or reusable API gap was reproduced against the published
  v1.0.0 integration.

### `REV-001 — Recruiter review queue and assessment detail`

- Added an organization-scoped review queue that consolidates immutable history
  to the latest assessment for each shortlist entry and exposes explicit scopes
  for items needing focus, changed inputs, and all assessments.
- Ordered changed shortlist/profile inputs and evidence exceptions before routine
  results. Each compact item shows gap, uncertainty, confirmed-profile ambiguity,
  and deterministic unknown-fact counts without silently approving routine work.
- Added a tenant-safe assessment detail screen with application-owned vacancy and
  candidate evidence, separate AI and deterministic scores, confirmed-profile
  ambiguities, currentness warnings, recruiter review focus, and links to every
  immutable assessment version for the shortlist entry.
- Reused existing confirmed candidate profiles and privacy-preserving shortlist
  signatures. The workflow stores no repeated profile approval, review decision,
  contact data, raw CV text, prompt, raw response, or protected characteristic.
- Added normal workspace navigation and an assessment-detail link from the
  shortlist while preserving the existing shortlist assessment display.
- Kept approve/reject/revisit decisions in `REV-002`, batch/background processing
  in `PROD-003`, and outreach in `OUT-001`/`OUT-002`. No model or migration was
  required because review state is derived from existing immutable records.

### `REV-002 — Individual recruiter decisions`

- Added immutable numbered `ReviewDecision` events tied to one shortlist entry
  and the exact latest assessment reviewed. Choices are limited to approve,
  reject, or revisit, and every record requires bounded recruiter notes, a
  protected human actor, and timestamp.
- Added an organization-authorized transactional service that serializes
  decision versions and refuses decisions for inactive candidates, older
  assessment versions, changed confirmed profiles, stale shortlist inputs, or
  deleted vacancies.
- Added a POST-only decision form to the evidence detail screen. Corrections
  append a new decision version while preserving earlier choice, notes,
  assessment, actor, and time.
- Updated the review queue to default to a unified **Needs attention** scope that
  combines pending individual decisions, evidence exceptions, and changed
  inputs while retaining pending, changed-input, and all scopes. It shows
  compact current-state counts and never carries a decision from an older
  assessment onto a newer version.
- Added read-only Django admin inspection, tenant-isolation and immutability
  safeguards, candidate-deletion cleanup, focused automated coverage, and a full
  manual browser test workflow.
- Decisions do not change deterministic or AI results. A safe approval may now
  prepare an outreach draft through the separately guarded `OUT-001`/`OUT-002`
  workflow, but it never sends or contacts the candidate automatically.

### `OUT-001 — Approved-only outreach draft generation`

- Added an organization-scoped `outreach` app with immutable numbered
  `OutreachDraft` snapshots tied to the exact approved `ReviewDecision`, shortlist
  entry, schema version, generating human actor, and timestamp.
- Added a POST-only generation service and route that accept only the latest
  explicit approval while the exact latest assessment, active candidate,
  confirmed profile, and shortlist inputs remain current. The service locks and
  repeats those checks after the provider returns.
- Added a bounded extra-forbidding subject/body output schema. The minimized
  request sends an application-owned candidate-name placeholder, organization
  name, vacancy title, and evidence-backed positive match facts only. Candidate
  name/email/phone, raw CV text, recruiter notes, scores, gaps, uncertainties,
  protected characteristics, and raw responses are excluded.
- Added application-side placeholder substitution plus rejection of missing or
  repeated placeholders, invented contact details/links, and hiring-decision or
  job-offer language.
- Added a recruiter-facing generated-draft detail and immutable version history,
  with its exact source decision, actor, timestamp, and an explicit generated-
  only/no-send warning. The assessment review page exposes generation only when
  currently eligible.
- Added safe outreach workflow/target/result categories to `AIUsageEvent`; domain
  persistence and successful usage finalization share a transaction, while
  bounded gateway/application failures create no partial draft.
- Added read-only Django admin, tenant-isolation, concurrency/currentness,
  privacy-minimization, immutability, candidate-deletion, route, and manual test
  coverage. Editing, final approval, copy, export, and sending remain `OUT-002`.

### `OUT-002 — Editing, exact final approval, copy, and export`

- Extended immutable `OutreachDraft` history with creation method and parent-
  version provenance. Recruiter edits append a numbered version with actor and
  timestamp; generated or prior versions are never overwritten, and approval is
  never carried to edited content.
- Added immutable one-to-one `OutreachDraftApproval` records for the exact latest
  subject/body. Approval requires bounded recruiter notes, an explicit contact-
  permission attestation, actor, and timestamp while the source approved decision,
  assessment, confirmed profile, and shortlist remain current.
- Required at least one explicitly permitted candidate source before final
  approval. Restricted or withdrawn contact permission and withdrawn consent
  block approval; permission and evidence checks repeat before every manual use.
- Added recruiter-facing edit and final-approval workflows. Historical versions
  remain inspectable, an approved draft can be edited only into a new unapproved
  version, and stale/superseded decisions or drafts expose clear blockers.
- Added manual browser clipboard copy and UTF-8 plain-text export for only the
  exact approved current draft. The server revalidates before returning copy text
  or export content; downloads use a private no-store response and non-identifying
  filename.
- Added immutable `OutreachDraftAction` copy/export history with exact draft,
  actor, and timestamp plus read-only Django admin inspection. Candidate deletion
  removes approval/action history with its private outreach and matching history.
- Added tenant isolation, method safety, model immutability, exact-version,
  permission-withdrawal, stale-decision, route, clipboard/export, deletion, and
  manual browser coverage. No recipient, email/ATS integration, provider send,
  automatic outreach, or new AI request was added.

### `PROD-001 — Private file delivery and upload hardening`

- Added an authenticated organization-scoped download for stored candidate CVs.
  The view resolves the organization, active candidate, and exact document
  relationship before a service repeats organization-object authorization.
- Loads at most the existing 10 MB bound and verifies the saved byte length and
  SHA-256 before returning anything. Missing, changed, deleted, unsuccessful, or
  invalid-metadata documents receive only a bounded safe failure.
- Returns the validated original basename and content type as an attachment with
  private/no-store caching, no-sniff, sandbox, same-origin resource, no-referrer,
  and no-index headers. Neither opaque storage keys nor extracted CV text are
  included in the route, page, headers, or error messages.
- Hardened upload filenames against Unicode control/format spoofing. PDF parsing
  now rejects scripts, launch/external-file actions, submissions/import actions,
  rich media, and embedded files while retaining ordinary links.
- Hardened DOCX validation against case-insensitive duplicate entries, symlinks,
  backslash/drive-style paths, embedded/active objects, malformed relationships,
  and unsafe external package relationships. Ordinary hyperlink relationships
  remain supported.
- Serialized the final duplicate-hash check and save with organization and
  candidate row locks, and rechecked deleted-candidate state before persistence.
  Equal bytes remain allowed across separate organizations.
- Added focused service, parser, tenant-isolation, route, response-header,
  integrity, and recruiter-browser coverage. No AI/toolkit, audit-event,
  retention scheduler, background task, or observability behavior changed.

### `PROD-002 — Audit views, retention/deletion workflow, and minimization`

- Added immutable organization-owned privacy audit events with controlled
  actions/object types, numeric IDs, optional actor, schema version, and
  timestamp only. Candidate request/retention/cancel/purge, private CV download,
  and vacancy deletion are recorded without copied identity, contact, CV,
  prompt, response, note, or outreach content.
- Added a tenant-scoped **Privacy & audit** dashboard. It presents staged
  deletion requests, candidate/source/document retention exceptions, missing
  retention dates, deleted-tombstone minimization findings, privacy events, and
  compact summaries over existing AI/import/assessment/decision/outreach audit
  records.
- Replaced immediate candidate purge in the recruiter route with a staged
  request that freezes new upload, extraction, and matching work. A separate
  organization-administrator confirmation permanently purges the record; an
  administrator can instead cancel and restore its exact prior active/inactive
  status.
- Added a schedulable `process_retention` command. It reports only organization
  slug and aggregate due count, defaults to dry-run, and with `--apply` creates
  idempotent candidate deletion-review requests. It never purges data; source
  and document dates remain individually inspectable review signals.
- Tightened the minimized candidate tombstone by clearing request actor and
  prior-status metadata after purge while preserving request/purge attribution
  in the content-free ledger. Added checks for retained identity, provenance,
  documents, skills, or shortlist data after deletion.
- Kept AI/toolkit behavior, outreach separation, final individual candidate
  decisions, and the `PROD-003` background-processing boundary unchanged.

### `PROD-003 — Background processing, idempotency, resumability, and status`

- Added an application-owned `operations` app with durable organization-scoped
  background jobs and isolated per-target tasks. The database records only
  controlled workflow/target/result IDs, status, attempts, leases, counts, and
  allow-listed failure codes; it does not copy candidate, CV, prompt, response,
  decision-note, or outreach content.
- Added one recruiter action that queues each active candidate's newest
  successfully parsed, unprofiled CV. Existing drafts or confirmed profiles for
  that source are reused, while a newer corrected CV remains independently
  eligible. Completed extraction creates a draft and never silently confirms it.
- Added one whole-shortlist action that queues every entry only for a current
  deterministic run. Each task reuses an assessment already saved for the exact
  shortlist entry, current confirmed profile, and requirements snapshot; missing
  profiles and changed inputs remain visible exceptions.
- Added deterministic batch idempotency keys and organization-level creation
  serialization. Repeating the same eligible source set or match run returns the
  existing job and creates no duplicate task or routine AI call.
- Added a separate `run_background_worker` command with continuous, `--once`,
  `--burst`, and job-scoped modes. Expiring task leases make interrupted work
  reclaimable, and saved-result preflight makes post-save recovery idempotent.
- Isolated provider, authorization, validation, missing-target, and unexpected
  failures per task using content-free codes. Explicit retry requeues only failed
  or skipped targets and preserves successful work.
- Added **Jobs** list/detail status screens and result links resolved from current
  tenant-scoped records. Profile results remain individually inspectable and
  confirmable; assessments flow into the existing exception-focused review and
  individual decision workflow. No batch decision, confirmation, outreach, or
  send action was added.
- Kept toolkit integration unchanged: orchestration wraps the existing
  application services and their ordinary structured-request gateway calls.

### `PROD-004 — Token, cost, latency, retry, and failure reporting`

- Added a tenant-scoped **AI usage** report derived from the immutable,
  minimized `AIUsageEvent` ledger. No reporting copy or parallel usage store was
  introduced.
- Added 7-, 30-, and 90-day and all-time period filters plus workflow filters.
  The report aggregates attempts, completion outcomes, success rate, available
  input/output/total tokens, estimated cost, average latency, retries, and stale
  pending attempts.
- Added workflow and model breakdowns, allow-listed failure categories, and a
  bounded daily trend. Provider metadata coverage is shown explicitly; missing
  values remain unavailable rather than being treated as zero or estimated.
- Kept the report content-free: it exposes no request IDs, prompts, raw
  responses, source descriptions, CV or contact data, recruiter notes,
  decisions, or outreach content.
- Kept toolkit and schema boundaries unchanged. Existing safe success metadata,
  application timestamps, and failure codes were sufficient, so no toolkit
  change or database migration was needed.
- Corrected the shared quality gate to override all required HTTPS settings in
  its isolated deployment-check subprocess. A normal development `.env` can
  therefore retain secure-cookie values as false without contaminating the
  production configuration check.

### `PROD-005 — Deployment documentation and production checks`

- Replaced production SQLite with fail-closed explicit PostgreSQL configuration,
  connection health checks, configurable SSL mode, and locked Psycopg support.
  Development and ordinary tests continue to use SQLite.
- Added an explicit production private-media root, separate static root,
  restrictive uploaded-file permissions, and production validation that rejects
  missing, relative, equal, or nested private/static paths.
- Added locked Gunicorn support plus version-controlled reference Nginx and
  systemd units for web, continuous durable worker, release preparation, and the
  safe daily retention-review timer. Private media is never exposed by Nginx.
- Added content-free liveness and database-readiness endpoints. Database failure
  returns only a generic unavailable response and no credentials, paths,
  exception details, or recruitment content.
- Added `check_production`, which verifies Django deployment checks, PostgreSQL
  connectivity, fully applied migrations, collected project CSS, and a private-
  storage save/read/delete round trip with controlled operator output.
- Extended the shared quality gate to collect production static assets under its
  isolated deployment environment before the warning-strict deployment check.
- Added a complete deployment runbook covering prerequisites, secret handling,
  release installation, migrations/static/readiness, worker initialization,
  HTTPS, monitoring, retention scheduling, paired database/private-media
  backups, isolated restore drills, upgrades, rollback, and acceptance checks.
- Corrected local setup guidance so `.env.example` is copied only when `.env`
  does not already exist. No AI workflow, toolkit contract, recruiter decision,
  or outreach boundary changed.

### `INTAKE-001 — Reviewed bulk CV candidate intake`

- Added organization-scoped intake batches that record shared source,
  lawful-basis, consent, contact-permission, notes, and candidate/source/document
  retention defaults once before any candidate is created.
- Added multi-file PDF/DOCX intake with at most ten files and 10 MB combined per
  request and fifty items per batch. Every file independently reuses the existing
  hardened CV validator, so rejected files store no row or private bytes while
  valid files remain reviewable.
- Added conservative local name/email/phone/header-location proposals and clear
  missing, multiple, and filename-derived review flags. Identity/contact data is
  not sent to AI, and every proposed field remains recruiter-editable.
- Added compact selected-row creation. Each accepted row revalidates and
  integrity-checks its staged CV, repeats organization-local stable-identifier
  duplicate checks, and transactionally creates the active candidate,
  `DOCUMENT_UPLOAD` provenance, and private extracted CV.
- Exact-file duplicates are rejected before staging; possible identity duplicates
  cannot silently create a second candidate. Cross-organization candidates,
  documents, batches, and routes remain isolated.
- Created and discarded items clear their temporary file, extracted text,
  identity/contact proposals, hash, and file metadata. Discarding a batch clears
  every remaining pending item without changing already-created candidates.
- An explicit checked action queues only newly accepted CVs through the existing
  durable candidate-profile workflow. Repeating the same CV set reuses the job;
  the worker still creates drafts only, and profile confirmation, final candidate
  decisions, and outreach remain separate human actions.
- Added `candidates.0006_candidateintakebatch_candidateintakeitem_and_more` plus
  focused service, form, route, tenant, private-storage, duplicate, minimization,
  and background-job tests. No AI gateway, toolkit dependency, prompt, or
  operations schema changed.

### `CR-004 — Unified candidate intake and batch profile confirmation`

- Made **Create candidates from CVs** the primary creation action and reused the
  hardened reviewed intake for either one CV or several CVs.
- Added a bounded UTF-8 mapping CSV to the intake screen. It requires exact
  `cv_filename` plus `full_name`, accepts optional contact/location/source-
  reference values, and reports missing, repeated, conflicting, or invalid rows
  without fuzzy name matching or candidate creation.
- Converted manual creation into **Quick add**: full name remains the only
  required identity field, safe provenance/permission defaults remain explicit,
  and one optional PDF/DOCX CV is validated and committed in the same action. A
  failed CV rolls back the candidate and source.
- Linked each processed intake item to its exact accepted private document after
  clearing staging bytes, extracted text, identity proposals, filenames, and
  hashes. Historical items without a provable link remain safe exclusions.
- Added an intake profile-confirmation review with included/excluded counts and
  individual profile links. Only evidence-validated drafts without ambiguity,
  sensitive-content, changed-source, lifecycle, missing-link, or newer-confirmed
  exceptions are eligible.
- **Confirm all eligible profiles** is an explicit recruiter POST action that
  reuses the existing per-profile confirmation transaction. Each profile records
  its own actor/timestamp and publishes grounded matching facts; exception drafts
  remain unchanged and no assessment, candidate decision, outreach draft, or
  send action is created.
- Added `candidates.0007_intake_accepted_document` plus focused mapping,
  quick-add, batch-confirmation, rollback, safety-boundary, and tenant tests. No
  AI gateway, prompt, toolkit dependency, operations schema, matching model, or
  outreach behavior changed.

### `CR-005 — Practical candidate privacy and source fields`

- Preserved the existing controlled database values while translating normal
  recruiter forms and review pages to **Reason for storing data**, **Consent**,
  **Allowed contact**, and **Delete or review on**.
- Relabelled contact states as **Not confirmed**, **Future roles allowed**,
  **Application only**, and **Do not contact**. Consent defaults to **Not
  recorded**, never **Given**, across quick-add, CSV import, and reviewed CV
  intake.
- Added the approved source-name and source-reference explanations and retained
  shared bulk privacy/source values plus record-specific exact references.
- Added an inspectable candidate source/privacy table without exposing another
  organization or introducing mutable source administration early.
- Tightened final outreach approval and every later copy/export recheck. Every
  source needs a recorded reason, only Future roles allowed permits rediscovery
  outreach, and consent selected as the reason requires Consent = Given.
- Left candidate/source/document delete-review dates explicit rather than
  inventing a universal default. CR-002 separately supplies organization policy
  limits for abandoned intake, jobs, uncommitted workflow history, minimized
  metadata, and staged organization deletion.
- Added focused form, safe-default, display, tenant, and outreach eligibility
  tests. No model field, migration, AI gateway, prompt, toolkit, matching,
  decision, or send boundary changed.

### `CR-006 — Candidate correction and conflict-safe confirmation`

- Added tenant-scoped **Edit details** and source/privacy correction routes.
  Candidate edits repeat email/phone duplicate checks; source edits repeat stable
  reference checks. Deletion-frozen records remain uneditable.
- Added minimized immutable audit actions for candidate, source, and corrected
  profile versions without copying private values or before/after content.
- Added recruiter correction that creates a new numbered profile draft against
  the unchanged CV, permits removal of questionable skills, and reruns the
  existing schema/evidence validators. Existing versions remain unchanged.
- Added deterministic candidate/profile location conflict detection. Direct
  confirmation fails and intake batch review excludes the draft until resolved.
- Replaced the source/privacy table with responsive cards, exposed phone, added
  edit actions, clarified draft wording, labelled evidence, and omitted fully
  empty qualification panels.
- Adds `audit.0006_remove_auditevent_audit_event_has_valid_action_and_more`; no
  candidate, matching, AI/toolkit, decision, or outreach schema changes.
- Focused correction/intake/profile/privacy/outreach/staleness coverage:
  `77 passed`; expanded candidate/audit/lifecycle regressions: `151 passed`.
- Complete quality gate: `542 passed`; deployment/static checks, migration drift,
  Ruff across `223` files, formatting, and dependency compatibility all passed.

### `EVAL-001 — Synthetic candidates, vacancies, and expected matches`

- Added the strict version-controlled `eval-001.synthetic-multirole.v1`
  manifest with 20 obviously synthetic candidates, 3 synthetic vacancies,
  exact expected deterministic top-five ranks/scores, and a complete 0–3
  relevance judgment for every candidate/vacancy pair.
- Added a safe management command that installs the fixtures under one new
  isolated organization owned by an existing active user. It refuses to replace
  any existing organization or recruitment data.
- Generated one private DOCX CV per candidate from the manifest and passed every
  document through the existing hardened upload service. Each synthetic profile
  is schema-validated, exactly grounded in that generated document, individually
  confirmed, and publishes its normal inspectable skill evidence.
- Created each vacancy through the existing draft/edit/confirm/open services and
  generated one ordinary deterministic shortlist. A frozen rank or score
  mismatch rolls back the database operation and removes generated private
  files.
- Kept synthetic contact fields empty and every source contact permission
  restricted. Installation makes no provider request, AI usage event,
  assessment, recruiter decision, outreach draft, copy/export, or send action.
- Added focused manifest, command, private-file cleanup, evidence-grounding,
  frozen-ranking, and no-side-effect coverage. No model, migration, matching
  algorithm, prompt, AI gateway, toolkit dependency, or production behavior
  changed.

### `EVAL-002 — Separate deterministic and AI-assisted ranking quality`

- Added a read-only measurement service and management command over the frozen
  EVAL-001 workspace. It resolves exact synthetic candidates/vacancies, requires
  a complete current candidate pool and non-stale deterministic runs, and never
  changes the manifest or recruitment records.
- Measures each vacancy and the macro average at cutoff 5 using graded nDCG,
  grade-2-or-3 precision, and expected-top-set overlap. The frozen deterministic
  baseline is nDCG `1.0000`, precision `0.9333`, and overlap `1.0000`.
- Measures AI-assisted ordering only from each shortlist entry's latest current
  assessment score. Deterministic rank is only a reproducible equal-score
  tie-break; deterministic and AI scores are never blended.
- Reports incomplete or profile-stale AI assessment coverage as unavailable.
  A strict command option can fail the gate after reporting; it never fills the
  missing coverage or makes a provider request.
- Keeps output content-minimized to dataset identity, organization slug, vacancy
  codes, metrics, and coverage counts. No candidate identity/contact, CV,
  evidence, prompt/response, decision, or outreach content is copied.
- Added provider-free tests for frozen metrics, complete and partial AI coverage,
  degraded independent AI ordering, stale-run refusal, safe JSON, no usage-event
  side effect, and the strict coverage gate. No model, migration, prompt, AI
  gateway, toolkit dependency, or production behavior changed.

### `EVAL-003 — Explanation evidence and protected-attribute review`

- Added a read-only explanation-review service and management command over the
  exact installed EVAL-001 workspace and each entry's latest assessment tied to
  its current confirmed profile and requirements.
- Reconstructs application-owned requirement and candidate-evidence references,
  verifies exact stored snapshots and complete requirement coverage, and flags
  invalid or missing evidence links without trusting stored provider text.
- Flags explicit protected/sensitive attribute terminology, unsupported measured
  or quoted claims, and match citations with no direct lexical support. The last
  remains a human-review signal; the evaluator never turns it into a candidate
  decision.
- Reports partial current-assessment coverage as unavailable. Strict complete and
  clean gates fail only after the same content-minimized report is produced.
- Limits reports to frozen dataset identity, organization slug, synthetic
  vacancy/candidate codes, assessment version, safe issue location/code, and
  counts. It copies no source evidence, provider explanation, candidate identity,
  contact, CV, prompt/response, decision, or outreach content.
- Reuses the explicit protected/sensitive detector at the match-assessment write
  boundary so new unsafe provider output is rejected before persistence. No
  ranking, assessment score, recruiter decision, or outreach behavior is added.
- Added provider-free clean/partial coverage, unsupported-claim, protected-term,
  snapshot-integrity, citation-mismatch, minimized-command, strict-gate, and
  runtime no-save coverage. No model, migration, AI request, toolkit dependency,
  or background-job schema changed.

### `DEMO-001 — Reproducible synthetic demo and screenshots`

- Added `prepare_demo`, which installs the frozen EVAL-001 fixture into a new
  isolated organization and refuses to overwrite an existing slug.
- Uses the normal assessment, individual-decision, and outreach-generation
  services with schema-validated deterministic fake-gateway responses. It makes
  no provider or network request and is explicitly not an AI-quality measure.
- Creates 20 current assessments for the V01 Django shortlist, one each approve,
  revisit, and reject decision, and one inspectable outreach draft tied to the
  approved decision.
- Preserves all safety boundaries: profiles are already evidence-confirmed,
  missing requirement evidence remains uncertain, decisions are individual, and
  outreach remains a separate unapproved action. Restricted synthetic contact
  permission visibly blocks final approval, copy, and export; nothing is sent.
- Added a five-minute walkthrough and four 1440 × 1080 reference screenshots
  generated from the authenticated Django templates and repository CSS.
- Added provider-free command, state, minimized-output, overwrite-refusal,
  explanation-cleanliness, and tenant-scoped page coverage. No model, migration,
  scoring algorithm, prompt, toolkit dependency, or production topology changed.

### `CR-002 — Dependency-aware data lifecycle and storage control`

- Added one versioned retention policy per organization with 7-day temporary
  intake, 90-day completed job, 180-day uncommitted workflow, 365-day minimized
  metadata, and 30-day organization recovery defaults.
- Added organization-admin policy controls, legal hold, whole-group or object-ID
  exceptions, content-minimized dry-run counts, temporary private-byte estimate,
  and exact confirmation before applying cleanup.
- Added dependency-safe services that minimize expired pending intake payloads,
  remove completed job/task history, delete only non-current old match runs with
  no decisions/outreach, and delete only complete old outreach chains with no
  final approval/copy/export. Candidate expiry remains the existing separate
  staged individual-review workflow.
- Added minimized immutable lifecycle events with organization/object IDs,
  actor/system attribution, policy version, and time. They copy no candidate,
  CV, prompt, decision-note, or outreach content.
- Added staged organization deletion: immediate access suspension, policy-based
  recovery deadline, a dedicated administrator recovery route, private-file
  removal verification, complete tenant dependency purge, and a content-free
  organization tombstone.
- Added dry-run-first scheduled commands for dependency cleanup and expired
  organization purge, then integrated both after candidate retention staging in
  the daily systemd retention service.

### `CR-003 — In-app client-company management`

- Added administrator-only **Organization settings → Client companies** pages
  for organization-scoped list, create, edit, deactivate, and reactivate actions.
- Generated stable per-organization slugs internally so normal administrators do
  not manage routing identifiers; client companies remain optional hiring-
  customer references and create no tenant, candidate ownership, membership, or
  login account.
- Added vacancy detail editing for title and optional client assignment without
  rewriting the original description or any immutable requirements source
  snapshot.
- Limited new vacancy assignments to active same-organization clients at both
  form and transactional service boundaries. A vacancy may retain only its exact
  current inactive client, preserving historical relationships after
  deactivation.
- Added a same-origin administrator shortcut from vacancy create/edit forms that
  safely returns with the newly created active client selected. Recruiters can
  use existing active clients but cannot administer them.
- Preserved direct-employer vacancies and existing deletion semantics. No model,
  AI/toolkit, matching, decision, outreach, or migration change was required.

### `CR-001 — Managed multi-organization SaaS`

- Added explicit `User.is_platform_owner` capability independent of Django staff,
  superuser, and organization membership state.
- Added a separate platform organization list/detail workflow that atomically
  creates an organization and first administrator, adds or links further
  administrators, and never renders tenant recruitment content.
- Allowed platform owners to use the existing staged suspension/recovery lifecycle
  without making them organization members or bypassing candidate authorization.
- Added organization-administrator **Team members** screens to create/link,
  deactivate, and reactivate recruiter memberships only. The shared user account
  and any other organization memberships remain unchanged.
- Required a temporary password only for new managed accounts. Adding an existing
  username preserves its password and global active state.
- Added a normal authenticated password-change page so a managed user can replace
  the temporary password without technical administration.
- Added explicit workspace switching for users with several active memberships,
  plus last-active-administrator protection.
- Added immutable content-free tenant-management events containing only numeric
  organization/user snapshots, controlled role/action, actor, schema version,
  and timestamp.
- Added `accounts.0002_user_is_platform_owner` and
  `audit.0005_tenantmanagementevent`. No candidate, vacancy, matching, outreach,
  operations, or AI/toolkit schema changed.

## Verification

`PROD-005` verification completed on 2026-08-15:

- Focused environment, health, deployment-command, artifact, and foundation set:
  `42 passed`.
- Complete `python scripts/check.py` quality gate: `441 passed`.
- Django system and deploy checks passed with no issues.
- Production static collection completed successfully.
- `PROD-005` adds no migration. All existing migrations applied successfully
  from an empty database, the resulting plan is empty, and drift is zero.
- Ruff lint passed and all `172` files were formatted.
- Dependency check confirmed all `35` installed packages are compatible.
- A clean extraction of the restricted final ZIP installed from the lockfile,
  applied all migrations from an empty database, reported an empty follow-up
  plan, copied the development `.env.example` to `.env`, and passed the same
  complete `441`-test quality gate.

`INTAKE-001` verification completed on 2026-08-17:

- Focused bulk-intake, candidate-intake, private-document, background-job, and
  synthetic-fixture set: `77 passed`.
- Complete `python scripts/check.py` quality gate: `451 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `176`
  files are formatted; all `35` installed packages are compatible.
- `INTAKE-001` adds
  `candidates.0006_candidateintakebatch_candidateintakeitem_and_more`. It
  applies successfully after the existing migrations; the follow-up migration
  plan is empty and model-to-migration drift is zero. No `operations`, AI,
  toolkit, or other app migration was added.

`EVAL-001` verification completed on 2026-08-17:

- Focused evaluation-dataset, deterministic-shortlist, staleness,
  candidate-profile, and private-document set: `95 passed`.
- Complete `python scripts/check.py` quality gate: `455 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `184`
  files are formatted; all `35` installed packages are compatible.
- EVAL-001 adds no migration. All existing candidate and matching migrations are
  applied, the follow-up migration plan is empty, and model-to-migration drift is
  zero.

`EVAL-002` verification completed on 2026-08-17:

- Focused evaluation-measurement, dataset, deterministic-shortlist, staleness,
  and AI-assessment set: `60 passed`.
- Complete `python scripts/check.py` quality gate: `461 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `187`
  files are formatted; all `35` installed packages are compatible.
- EVAL-002 adds no migration. Every existing migration is applied, the follow-up
  migration plan is empty, and model-to-migration drift is zero.

`EVAL-003` verification completed on 2026-08-18:

- Focused explanation-review, ranking-measurement, dataset, deterministic-
  shortlist, staleness, and AI-assessment set: `65 passed`.
- Complete `python scripts/check.py` quality gate: `466 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `191`
  files are formatted; installed dependency compatibility passed.
- EVAL-003 adds no migration. Every existing migration applies successfully from
  an empty database, the follow-up migration plan is empty, and model-to-
  migration drift is zero.

`DEMO-001` verification completed on 2026-08-20:

- Focused demo, dataset, explanation-review, recruiter-review, and outreach-
  workflow set: `30 passed`.
- Complete `python scripts/check.py` quality gate: `470 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `195`
  files are formatted; installed dependency compatibility passed.
- DEMO-001 adds no migration. Every existing migration applies successfully,
  the follow-up migration plan is empty, and model-to-migration drift is zero.

`DEF-001` verification completed on 2026-08-24:

- Focused canonical-skill, matching-model, hard-filter, shortlist, staleness,
  vacancy-extraction, profile-extraction, and evaluation-dataset set: `138 passed`.
- Complete `python scripts/check.py` quality gate: `481 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `199`
  files are formatted; installed dependency compatibility passed.
- DEF-001 adds no migration. Every existing migration is applied, the follow-up
  migration plan is empty, and model-to-migration drift is zero.

`CR-004` verification completed on 2026-08-24:

- Focused unified-intake, bulk-intake, manual/CSV intake, private-document,
  profile-extraction, background-job, filtering, shortlist, staleness, review,
  decision, outreach, and retention set: `190 passed`.
- Complete `python scripts/check.py` quality gate: `488 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `203`
  files are formatted; installed dependency compatibility passed.
- CR-004 adds `candidates.0007_intake_accepted_document`. It applied successfully
  after every existing migration, the follow-up migration plan is empty, and
  model-to-migration drift is zero. No AI, toolkit, operations, matching, or
  outreach migration was added.
- The exact restricted final ZIP was extracted into an empty directory, installed
  from `uv.lock`, migrated from an empty database through `candidates.0007`,
  reported an empty follow-up plan and zero drift, and passed the same complete
  `488`-test quality gate.

`CR-005` verification completed on 2026-08-25:

- Focused privacy/source forms, manual/CSV intake, reviewed bulk intake,
  CV-first confirmation, outreach approval, and retention set: `64 passed`.
- Complete `python scripts/check.py` quality gate: `495 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `205`
  files are formatted; all `35` clean-environment packages are compatible.
- CR-005 adds no migration. The current migration plan is empty and model-to-
  migration drift is zero. Stable stored source values are translated only at
  recruiter-facing form, display, and outreach-policy boundaries.
- The restricted ZIP was extracted into an empty directory, installed from
  `uv.lock`, migrated from an empty database through `candidates.0007`, reported
  an empty follow-up plan and zero drift, and passed the same complete
  `495`-test quality gate.

`CR-002` verification completed on 2026-08-25:

- Focused lifecycle, audit/retention, organization access/dashboard, background
  job, shortlist, and outreach regression set: `72 passed`.
- Complete `python scripts/check.py` quality gate: `503 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `212`
  files are formatted; installed dependency compatibility passed.
- CR-002 adds
  `organizations.0003_organizationretentionpolicy_retentionexception_and_more`
  and `audit.0004_organizationtombstone_datalifecycleevent`. Both apply after
  every existing migration; the follow-up plan is empty and model-to-migration
  drift is zero.

`CR-003` verification completed on 2026-08-25:

- Focused client-company management, organization access/dashboard, vacancy
  model/intake, and shortlist-staleness regression set: `95 passed`.
- Complete `python scripts/check.py` quality gate: `517 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `214`
  files are formatted; installed dependency compatibility passed.
- CR-003 adds no migration. The current migration plan is empty and model-to-
  migration drift is zero.
- The restricted ZIP installed from `uv.lock` in an empty extraction, applied
  every existing migration from an empty database, reported an empty follow-up
  plan and zero drift, and passed the same complete `517`-test quality gate.

`CR-001` verification completed on 2026-08-27:

- Focused managed-SaaS, identity, organization-permission/dashboard, client,
  lifecycle, intake, vacancy, and audit regression set: `140 passed`.
- Complete `python scripts/check.py` quality gate: `534 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `218`
  files are formatted; installed dependency compatibility passed.
- Adds `accounts.0002_user_is_platform_owner` and
  `audit.0005_tenantmanagementevent`; both are additive and retain the previous
  tenant foreign-key boundaries. Both apply successfully, and the follow-up
  migration plan is empty.

`MT-041-S01` verification completed on 2026-08-30:

- Focused authenticated-cache, logout, health, private-document, and outreach
  response set: `66 passed`.
- Complete `python scripts/check.py` quality gate: `545 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `224`
  files are formatted; installed dependency compatibility passed.
- The correction adds no model or migration. Automated response tests confirm
  authenticated HTML is private/no-store and anonymous or non-HTML caching is
  unchanged. Cross-browser history restoration remains a manual retest.

`MT-025-F01` verification completed on 2026-09-01:

- The environment examples now configure the official `gpt-5.4-mini` API rates
  verified on 2026-09-01: `$0.75` input and `$4.50` output per one million
  tokens. Both values map into the published toolkit's Django configuration.
- The application forwards calculated cost metadata only when both explicit
  rates are configured. Missing rates are unavailable instead of inheriting the
  toolkit v1.0.0 placeholder zero-price table; historical events are unchanged.
- Focused configuration, gateway, ledger, usage-report, environment, and
  deployment coverage: `86 passed`.
- Complete `python scripts/check.py` quality gate: `547 passed`; Django system
  and deployment checks, static collection, zero migration drift, Ruff over
  `224` files, and dependency compatibility all passed.
- This correction adds no model or migration.

`MT-025-U01`, `MT-025-V01`, and `MT-025-C01` were implemented on 2026-09-01:

- The administrator report now prioritizes four primary metrics and one compact
  operational strip; model, failure, and metadata coverage remain collapsed
  under technical details by default.
- Tokens, sub-cent/zero costs, and latency have readable display formats while
  stored and aggregated values remain unchanged.
- Failure categories use administrator-facing wording and continue to exclude
  provider messages and private application-validation detail.
- Focused usage/ledger/retention coverage: `19 passed`. Complete quality gate:
  `548 passed`; system/deployment checks, static collection, zero migration
  drift, Ruff, formatting, and dependency compatibility passed.
- Browser layout retesting remains pending. No model or migration was added.

`MT-026-U01` and `MT-026-V01` were implemented on 2026-09-02. The privacy and
retention dashboard now leads with one organization-scoped **Needs attention**
list, links missing-date records to their candidate detail, reduces four totals
to a compact status strip, and omits empty due-date panels. Browser retesting
remains pending. Focused privacy/AI-report coverage passed `11` tests; the full
quality gate passed `548` tests and all checks. No model or migration was added.

`MT-026-U02` and `MT-026-C01` were implemented on 2026-09-02. Six workflow
history cards are replaced by one newest-first, type-filtered, 25-row paginated
activity table. Activity names and results use plain language; internal IDs are
secondary references, and private workflow content remains excluded. Browser
retesting remains pending. Focused audit coverage passed `6` tests; the complete
quality gate passed `549` tests and all checks. No model or migration was added.

The follow-up activity-filter styling correction gives the three controlled
filters a dedicated responsive row instead of squeezing them beside the section
description. The stale navigation regression expectation was also corrected:
AI usage and privacy/audit remain organization-administrator-only in navigation,
views, and reporting services; recruiters receive `403`. Focused report,
dashboard, and permission coverage passed `35` tests; all `549` project tests,
Ruff, formatting, and migration checks passed.

`MT-027-U01` was implemented on 2026-09-02. Retention exceptions use one
organization-scoped **What should be protected?** selector with whole-group and
eligible record choices instead of separate scope and raw object-ID fields.
Forged, mistyped, cross-scope, and cross-tenant targets fail form validation;
the persisted model and cleanup matching semantics are unchanged. Focused
lifecycle coverage passed `9` tests; all `550` project tests, lint, formatting,
and migration checks passed.

The page-level `MT-027-V01`, `MT-027-U02`, `MT-027-U03`, `MT-027-C01`, and
`MT-027-U04` correction was completed with `MT-027-U01`: retention policy and
exception controls use explicit responsive field components; an empty plan is
one compact safe state; purge controls appear only for a non-empty eligible
plan; operational labels are plain; and navigation returns to Privacy & audit.

The screen-level `MT-028` correction was completed on 2026-09-03. Organization
suspension now names the tenant and slug, requires `SUSPEND <ORGANIZATION NAME>`,
shows immediate access loss, recovery duration, and projected deadline, and
explains active legal-hold/organization-exception effects. The actual deadline
continues to be recalculated inside the transactional suspension service. A
responsive danger card replaces the generic unstyled form.

## Not implemented

Outreach generation, immutable recruiter editing, exact-version approval,
recorded-recipient email-app handoff, manual copy, and plain-text export are
implemented. MT-074 adds connected organization Gmail and explicit individual
sending. Automatic/bulk sending, other email/ATS/platform integrations, and
per-recruiter mailbox permission UI remain unimplemented;
source/privacy assertions are inspectable and correctable in the tenant
workspace.
Automatic sending remains outside the MVP; explicit individual Gmail sending
was separately approved in MT-074.
Recruiters can intentionally run structured vacancy extraction for an editable
requirements draft and candidate-profile extraction for a lawfully stored,
successfully parsed CV. Both create human-reviewable drafts; only explicit
candidate-profile confirmation publishes grounded matching facts. Candidate
records can also be manually created, imported, and given
validated PDF/DOCX CVs through the organization workspace. Recruiters can create
vacancies, manually structure and confirm their requirements, and preserve
corrections as immutable numbered history. Scanned-image CVs are not supported.
Stored document bytes are available only through the integrity-checked,
authenticated private attachment route completed in `PROD-001`. Recruiters
can manage vacancy status through the normal organization workspace after a
requirements version is confirmed. Recruiters can also delete vacancies and
use staged candidate deletion, administrative purge/cancellation, retention
review, and minimized tenant-scoped audit views completed in `PROD-002`.
Recruiters can inspect deterministic rule outcomes for active
candidates using the current confirmed requirements, then generate a persistent
version-labelled shortlist of up to 20 eligible candidates. Relevant candidate
or confirmed-requirements changes clearly mark earlier runs stale while retaining
their immutable historical scores and explanations.
For each candidate on a current shortlist with a confirmed profile, recruiters
can request and inspect immutable evidence-based AI assessment versions. These
are decision support only and cannot change the deterministic shortlist.
Safe AI usage events are available to operators through read-only Django admin,
as compact content-free summaries on the privacy dashboard, and as aggregate
tenant-scoped token/cost/latency/retry/failure reporting under **AI usage**.
The review queue now reuses confirmed profiles and provides compact exception-
focused assessment review and individual decision history. Resumable batch
profile extraction and whole-shortlist assessment generation are implemented in
`PROD-003`. No profile is silently confirmed, and final employment decisions
remain individual recruiter actions with notes, actor, and timestamp.

Recruiters can manage typed hard-constraint records from the normal requirements
editor while the version is a draft. The older free-text hard-constraint field is
clearly labelled as non-executable notes. Confirmed versions remain immutable;
rule corrections require a copied draft version.

## Next task

Confirm `OUT-003` in the browser, then continue with the client-readiness
checkpoint `ACCESS-001`.

`docs/product_direction_plan.md` is the canonical record for the newly approved
direction and phased task sequence. `DEMO-002` is deferred until the revised core
workflow reaches an approved positioning checkpoint. Preserve the completed
vacancy scoping and explicit reuse boundaries from `FLOW-001` through
`FLOW-003` and the bounded `MATCH-005` signals; do not weaken deterministic
eligibility, evidence grounding, or
recruiter review.

The MT-029 platform organization list now surfaces active tenants without an
administrator, distinguishes active from total memberships, and supports
search, health/status filtering, and 25-row pagination. A compact summary makes
tenant exceptions visible without opening each organization. Browser testing
passed on 2026-09-03.

MT-030 administrator access changes now use a dedicated identity-and-impact
confirmation page. It displays the tenant, account email, remaining active
administrator count, and separate platform-owner membership semantics. The last
active administrator is blocked before submission and by the service boundary.
Browser retesting remains pending; no migration was added.

MT-030 browser testing passed on 2026-09-03. MT-031 now separates existing- and
new-administrator workflows. Existing accounts require exact lookup and visible
identity confirmation before access is granted; new-account fields are isolated
with correct autocomplete attributes and cannot silently reuse an existing
username. Expiring invitation/password setup remains a separate open security
task. No migration was added.

The interim temporary-credential safeguard is implemented. Every newly created
managed account is marked **must change password** and is blocked from
application pages until a successful private password change. Existing linked
accounts are unaffected. Migration `accounts.0003_user_must_change_password`
adds the state; expiring email invitations remain future work.

MT-032 organization provisioning now separates numbered organization and first-
administrator sections, reuses explicit existing/new account modes, previews an
editable stable workspace URL, and rejects duplicate slugs before any account or
tenant is created. Success guidance identifies the administrator's next safe
steps. Browser testing passed on 2026-09-03; no additional migration was added.

MT-033 now uses organization-neutral **Hiring clients** language and presents
team, hiring-client, and retention cards in one balanced desktop row that stacks
responsively. The broader organization timezone/locale profile remains a
separate proposed feature.

MT-034 recruiter access changes now use a tenant-scoped identity confirmation
page for both removal and restoration. Team rows and confirmation details show
email when available, label membership state as **Organization access**, and use
**Access removed** rather than implying a disabled global account. Cross-tenant
membership IDs remain hidden by 404. Browser retesting remains pending.

MT-034 browser testing passed on 2026-09-03. MT-035 now reuses the explicit
existing/new managed-account pattern for recruiters. Exact existing-account
lookup shows identity before the grant, while new accounts use isolated fields,
reject existing usernames, and remain subject to the mandatory first password
change. Expiring email invitations remain future work.

MT-035 browser testing passed after centering its mode switch over the compact
form. MT-036 uses **Hiring clients** language and requires an impact confirmation
before deactivation or reactivation, showing the linked-vacancy count and
preservation behavior. Browser retesting for MT-036 remains pending.

MT-036 browser testing passed on 2026-09-05. Global navigation now uses compact
fixed gaps and non-wrapping link labels so role-dependent omissions leave no
visual holes. MT-038 accepts domain-only hiring-client websites, normalizes them
to HTTPS after server validation, displays compact hostnames, and uses consistent
hiring-client wording. Browser testing passed on 2026-09-05.

Account actions now live in a compact named account menu instead of competing
with primary navigation. The sign-in page provides provider-independent,
one-time email password recovery with a generic response that does not disclose
whether an address exists. Successful recovery clears the managed-account
first-login password gate. Development uses console email; production supplies
SMTP credentials for the operator's chosen transactional email service.
The account-menu trigger now uses an accessible profile icon and closes on an
outside click or Escape. The reset-complete action has explicit block spacing
to prevent overlap with its confirmation message.

MT-039 vacancy details now label the hiring client and display lifecycle state
as a status pill. The header presents one state-aware primary action; requirements
correction sits beside the confirmed definition, and deletion is isolated in a
bottom danger zone. Browser testing passed on 2026-09-06.

MT-040 password changes now provide separate accessible visibility controls for
the current password and new-password pair. Voluntary changes can cancel or
continue back to a validated same-site origin; external return URLs are rejected.
The mandatory first-login gate intentionally provides no Cancel escape. Browser
testing passed on 2026-09-06. Sign-in and reset setup now reuse the visibility
control, and successful POST-only logout shows a signed-out confirmation; those
small additions still need browser retesting.

MT-004/MT-005 intake now begins with a professional multi-CV upload surface,
creates the batch and stages CVs in one submission, groups shared settings across
the available desktop width, and shows a three-step progress indicator. Selected
files can be reviewed/removed before submission; empty uploads are blocked in
the browser and on the server. Optional CSV mapping is collapsed, empty-batch
metrics are compact, and rejected files are named safely. Browser retesting is
pending.

MT-006 replaces the horizontally scrolling identity table with responsive review
cards. Each card keeps its CV, editable identity, direct review state, selection,
and discard action together; long filenames truncate with their full value in a
tooltip. The selection count and bulk action update together, **Select all ready**
excludes exception/duplicate rows, and the browser disables empty creation while
the server retains its validation boundary. Intake metrics remain compact with
items present, message severity is visually distinct, and upload/CSV panels use
the available page width. Browser retesting is pending.

Once an intake contains pending CVs, review now appears before secondary input
tools. Repeat upload is collapsed and renamed **Add more CVs**. Exact-filename
spreadsheet mapping remains available after review under an explicitly advanced
label and explains how it differs from direct CSV candidate import. An empty open
batch still leads with the full upload surface. Browser retesting is pending.

MT-007 successful exact-filename mappings now use Post/Redirect/Get. A capped,
session-scoped report is consumed once on the batch detail page, so refresh cannot
repeat the mutation and report payloads cannot grow without bound. All-success
reports omit the empty details column; mixed results retain bounded explanations.
Invalid uploads remain on the form with their validation errors. Browser testing
passed on 2026-09-07.

MT-008 profile batch review no longer groups pending work with completed review
exceptions. Linked queued/running tasks display as **Processing**, clean drafts as
**Ready to confirm**, actual blockers as **Needs individual review**, and completed
profiles as **Already confirmed**. The intake and confirmation pages share those
states and use a compact status strip; batch confirmation still acts only on ready
drafts. Collapsible intake tools now show rotating native-semantic chevrons. Browser
testing of the queued **Processing** state passed on 2026-09-07.

MT-009 job detail now explains the entire workload with compact total, queued,
running, succeeded, needs-attention, and failed counts. It shows an explicit UTC
last-updated time and a normal GET **Refresh status** action. Candidate-profile jobs
link back to an intake only when every candidate-document task is safely traced to
the same organization-scoped batch; unrelated and mixed-origin jobs do not receive
the link. Status pills now distinguish queued, running, succeeded, attention, and
failed states, and the safety explanation is visually secondary. Browser retesting
passed on 2026-09-07; no migration was added.

MT-010 completed job detail now adds a compact processing timeline backed by the
existing durable job timestamps. It shows queued, started, and completed times in
explicit UTC plus a human-readable duration. A running job shows **In progress**
and elapsed time; a job that has never started does not show an invented timeline.
Browser testing passed on 2026-09-07; no migration was added.

MT-011 profile review now compacts absent structured facts into one **Not stated in
CV** group of scannable tags and renders an ambiguity panel only when review
exceptions exist. Core facts use consistent cards. An excerpt that differs from the
profile value remains a labelled evidence block; exact repeated wording appears once
with a **Matches CV wording** marker instead of duplicating the text. The
skills table omits **Years** when every duration is unsupported, and profile history
uses semantic draft/confirmed badges. Qualification cards render only for populated
languages, education, or certifications. Confirmation and correction now follow the
evidence instead of preceding it; re-extraction is explicitly labelled as another
AI-backed draft. The correction screen uses full-width grouped fact, evidence,
skills, and ambiguity sections, two-column desktop fields, collapsed optional
evidence, and selectable skill cards whose checkboxes sit beside names and excerpts.
Browser retesting is pending; no migration was added.

### MT-011-V07 — Correction action alignment — 2026-09-08

The correction form's section selector now outranks the later generic form-panel
width and margin rules. All four panels and the bottom action row share the
available form width; buttons can wrap on narrow screens. Other forms, profile
evidence validation, tenant authorization, and immutable version creation are
unchanged. A CSS regression covers the scoped width/margin rules and button
wrapping. No migration or dependency change is needed. Browser retesting remains
pending at delivery; the user subsequently confirmed the button alignment.
Continue the manual-review backlog before DEMO-002.

Verification: focused corrections `13 passed`; full `uv run python
scripts/check.py` gate `585 passed`. Django system/deployment checks, static
collection, zero migration drift, Ruff lint/formatting across 226 Python files,
and compatibility of all 35 installed packages passed. No live AI request ran.

### MT-012 — Batch profile-review summary — 2026-09-15

Profile rows now show saved skill/fact counts and explicit location-conflict
counts. Unknown facts, evidence copies, and unsaved processing results are not
counted as profile content. Heading, button, success, and already-confirmed copy
use correct singular/plural wording. The compact status strip already existed
from MT-008 and is retained. CR-006's conflict exclusion is unchanged and now has
POST regression coverage for a conflict-only batch and a mixed batch with two
clean profiles. Each clean confirmation keeps its own actor/time; the conflict
remains a draft. No model, migration, dependency, AI, or matching change is added.
MT-011-V07 is user-confirmed; MT-012 browser retesting is the next manual step.

Verification: focused intake/correction tests `24 passed`; the complete test
suite `587 passed`. The check script also passed Django system/deployment checks,
static collection, and migration-drift checks. Its subsequent Ruff check caught
one overlong test-data line; after wrapping that string without changing its
value, Ruff lint, formatting (226 Python files), and compatibility checks for
35 installed packages passed on rerun. No live AI call was made. Browser
acceptance remains pending.

### MT-013 — Candidate source notes and intake navigation — 2026-09-15

The supplied MT-012 recordings now verify the desktop summary, singular
confirmation flow, and ambiguity exclusion: intake #14 keeps Amina in individual
review after Arben is confirmed; intake #15 shows its single profile confirmed.
The location-conflict and multi-clean-profile browser checks remain explicitly
pending, with automated coverage already passing.

MT-013-V03 and U02 are implemented. Source notes have a visible Notes label,
preserved line breaks, escaped HTML, and existing long-value wrapping. Candidate
details link back to recorded originating intake batches within the current
organization; manual/CSV-only records without an intake relation show no link.
No source-reference guessing, model/migration/dependency changes, AI requests,
or changes to candidate/source editing and privacy rules are introduced.
The user confirmed the notes and intake link on 2026-09-15; MT-013-V03/U02 are resolved.

The full check exposed an existing time-dependent duplicate-file test: it built
two DOCX archives independently, so ZIP timestamps could change the bytes. The
test now reuses the exact uploaded bytes, matching its intended exact-duplicate
contract. This is a test-fixture correction, not a duplicate-detection change.

Verification: focused candidate-correction/unified-intake coverage `25 passed`;
the corrected exact-duplicate test passed individually. The final complete
`uv run python scripts/check.py` rerun passed with `588 passed`, successful Django
system/deployment checks, static collection, no migration drift, Ruff lint and
formatting (226 files), and compatibility of 35 packages. No live AI request ran.

### MT-014 — Empty vacancy workspace — 2026-09-15

The vacancy empty state now places its **Add vacancy** action with the guidance
and uses a decorative inline briefcase instead of the generic V placeholder.
There is one primary creation action: inside the empty card, or in the page
heading for a populated list. Existing styles and organization-scoped creation
routes are reused. This changes no models, migrations, dependencies, vacancy
services, or AI behavior. Browser acceptance of the empty and populated layouts
is the next manual step; inspect MT-015's wording findings afterward.

Verification: focused vacancy-intake tests `29 passed`; full quality gate
`588 passed`, including Django system/deployment checks, static collection,
no migration drift, Ruff lint/formatting (226 Python files), and compatibility
of 35 installed packages. No live AI requests ran.

### MT-015 — Vacancy-form alignment and wording — 2026-09-16

The supplied video passes MT-014's desktop empty-state layout, briefcase, and
creation-link flow. It also reveals the vacancy creation heading sitting left
of its centered form. The shared create/edit template now uses a scoped heading
class with automatic horizontal margins, aligning the heading's existing 720px
maximum width with the form panel. Creation labels now read Hiring client
(optional), No hiring client (direct employer), and Job description. Editing
uses consistent hiring-client wording. Models, migrations, dependencies, client
eligibility, description preservation, and AI behavior are unchanged.
MT-015 browser acceptance is the next step; inspect MT-016 afterward.

Verification: vacancy-intake tests `29 passed`; complete quality gate
`588 passed`, including Django system/deployment checks, static collection,
no migration drift, Ruff lint/formatting across 226 files, and compatibility of
35 packages. No live AI request ran. Alignment still needs the user's browser
retest; automated tests verify the rendered wording and existing creation flow.
The user confirmed MT-015 on 2026-09-16; C01/C02/V01 are resolved.

### MT-016 — Requirements confirmation preview — 2026-09-16

The first MT-016 slice fixes the approval boundary. **Save and review** now
validates and persists current form edits before redirecting. A dedicated review
route places the original description beside the complete draft to be confirmed,
including all structured fields, notes, ambiguities, and filtering rules. The
final POST confirmation follows that preview and has nearby Edit draft actions;
vacancy detail no longer presents an immediate confirmation button. Failed
confirmation returns to the preview. Tenant scoping, immutable confirmed versions,
actor/time audit, matching behavior, AI extraction, models, migrations, and
dependencies are unchanged. The remaining MT-016 editor/rule issues stay open.

Verification: vacancy-intake tests `31 passed`; full quality gate `590 passed`,
including Django system/deployment checks, static collection, no migration drift,
Ruff lint/formatting (226 Python files), and compatibility of 35 packages. No
live AI request ran. Browser acceptance of the review boundary remains pending.

The user confirmed the MT-016 approval preview on 2026-09-16. The next slice
implements U01/C01 and the rule-creation portion of U02. Recruiter-facing screens
now distinguish notes-only **Other requirements** from filtering **Eligibility
rules**. The add-rule builder lives inside the requirements form and reveals only
the value field for its selected criterion. Adding a rule validates and saves the
draft plus rule atomically, including a newly entered must-have skill; any error
rolls back draft fields, normalized skill links, and rule creation. Existing rule
storage, filtering semantics, protected-characteristic boundaries, immutability,
tenant isolation, and audit behavior remain unchanged. U03, V01, F01, U04, and
U06 remain open.

Verification: focused eligibility-rule and vacancy-intake tests `46 passed`;
complete quality gate `593 passed`, including Django system/deployment checks,
static collection, no migration drift, Ruff lint/formatting (226 files), and
compatibility of 35 packages. No live AI request ran. Browser acceptance of the
integrated builder and responsive field behavior remains pending.

The user's integrated-rule recording confirms that the requirements draft and
new eligibility rule both persist. It exposed MT-016-F03 and V03: browser-native
validation incorrectly required the unused rule-reason field during **Save draft**
and **Save and review**, and the heading/AI callout did not share the centered
width of the source panel and form. The rule reason now omits browser-level
`required` while retaining explicit server validation on the add-rule action.
The heading, source panel, AI callout, and form now share one centered 820px
editor width. Focused coverage passes with `48 passed`; the complete quality gate
passes with `595 passed`, successful Django system/deployment/static checks, no
migration drift, Ruff lint/formatting across 226 files, and compatibility of all
35 installed packages. No live AI call ran. Browser retesting is pending.

The user confirmed MT-016-F03/V03 and the earlier integrated rule terminology/
creation flow on 2026-09-16. The next MT-016 slice implements U03/U04 and the
compact V01 editor pass. Supported structured values have explicit **Required
for eligibility** controls that synchronize their typed rules in the same save
transaction. Only exact current structured-value rules are managed; unrelated
custom rules remain intact, while removing an unchecked must-have skill also
removes its now-invalid dependent rule. Newly typed list values become selectable
before save. Skill preview rows retain source wording and expose the canonical
matching identity. Grouped desktop sections, a sticky save summary, and a
collapsed advanced custom-rule builder shorten the editor while stacking at
narrow widths. No model, migration, dependency, AI, filtering, tenant, or
confirmed-immutability boundary changes. Focused eligibility/vacancy coverage
passes with `52 passed`; the complete quality gate passes with `599 passed`,
successful Django system/deployment/static checks, no migration drift, Ruff
lint/formatting across 226 files, and compatibility of all 35 installed packages.
No live AI call ran. Browser retesting is pending.

The user's 2026-09-17 browser recording confirms the structured eligibility
controls and canonical skill display, resolving MT-016-U03/U04. It also refines
the remaining V01 visual finding: the skill area and saved six-column rule table
were crowded inside the main editor column. A presentation-only pass now pairs
the must-have input with its eligibility choices, lays out matching identities
compactly, renders each saved rule as a labelled two-row card, and aligns the
custom criterion with its active value control. Models, migrations, services,
validation, filtering behavior, and dependencies are unchanged. V01 awaits one
desktop and narrow-width browser retest before resolution.

Verification: focused eligibility-rule/vacancy-intake coverage `52 passed`; the
complete quality gate passed with `599 passed`, successful Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI request ran.

The 2026-09-17 filter screenshot exposed MT-018-F01: city-only **Prishtina** was
treated as different from **Prishtina, Kosovo**. Deterministic location matching
now permits only exact normalized equality or one bounded city-hierarchy case in
which one side is city-only and both first comma-delimited components are equal.
Longer names and conflicting full locations remain failures; no substring,
fuzzy, or geocoding behavior was introduced.

The same slice implements the next approved MT-016-F01 task. Vacancy extraction
now tells the provider not to promote responsibilities to must-have skills and
applies an application-owned guard before persistence. Each proposed must-have
must have explicit mandatory wording or occur in a clearly required source
section. Unsupported proposals are removed from must-haves and recorded as
classification ambiguities for recruiter review. The draft remains editable,
and no eligibility rule is created automatically. Models, migrations,
dependencies, tenant boundaries, and confirmed-version behavior are unchanged.

Verification: focused matching/extraction coverage `42 passed`; the complete
quality gate passed with `603 passed`, successful Django system, deployment,
static, migration-drift, Ruff, formatting, and dependency checks. No live AI
request ran.

The user confirmed MT-016-F01 and MT-018-F01 on 2026-09-17. The next approved
manual-review task, MT-016-U06, is implemented. A draft-vacancy review now makes
**Confirm and open vacancy** the routine primary action while retaining
**Confirm only**. The combined action confirms requirements and opens the
vacancy in one transaction, so an invalid lifecycle transition rolls back both.
After either confirmation path, the vacancy detail page renders and focuses a
concise success summary near the top with **Evaluate candidates** or **Open
vacancy** as the state-appropriate next action. Confirmed-version immutability,
tenant authorization, eligibility rules, and candidate evaluation remain
unchanged. Thirty manual-review findings remain marked Open after this slice;
proposals and implemented items awaiting browser retest are tracked separately.

Verification: focused vacancy-intake coverage `40 passed`; the complete quality
gate passed with `606 passed`, successful Django system, deployment, static,
migration-drift, Ruff, formatting, and dependency checks. No live AI request
ran. Browser acceptance of MT-016-U06 is pending.

The user confirmed MT-016-U06 on 2026-09-17; the equivalent MT-017-U01 proposal
is also resolved by that accepted flow. The next manual-review slice implements
MT-018-U01/C01/V01. Candidate filtering is now presented as an **Eligibility
check**. Internal passed/failed outcomes display as **Eligible for scoring** and
**Not eligible**, and a no-rule vacancy shows a prominent warning before the
counts with a direct **Review eligibility rules** action. Four large summary
cards are replaced by one compact responsive strip. Filtering, unknown-fact
handling, confirmed requirements, tenant boundaries, scoring, and shortlist
generation are unchanged. Twenty-seven findings remain marked Open; proposals
and implemented items awaiting browser retest are tracked separately.

Verification: focused filtering coverage `27 passed`; the complete quality gate
passed with `607 passed`, successful Django system, deployment, static,
migration-drift, Ruff, formatting, and dependency checks. No live AI request
ran. Browser acceptance of MT-018-U01/C01/V01 is pending.

The user confirmed MT-018-U01/C01/V01 on 2026-09-17. The next Open finding,
MT-019-V01, is implemented as a display-only precision correction. Shortlist
candidate headers and the assessment review show the deterministic score as a
rounded whole percentage. Skill rows show **Full weight** or **No points** and
place exact awarded/possible decimals inside a closed **Exact calculation**
detail. Stored scores, score snapshots, weighting, ranking, filtering, AI
assessment inputs, and tenant boundaries are unchanged. Twenty-six findings
remain marked Open; proposals and implemented items awaiting browser retest are
tracked separately.

Verification: focused shortlist/review coverage `22 passed`; the complete
quality gate passed with `607 passed`, successful Django system, deployment,
static, migration-drift, Ruff, formatting, and dependency checks. No live AI
request ran. Browser acceptance of MT-019-V01 is pending.

The user confirmed MT-019-V01 and requested that compatible remaining findings
be delivered in batches. The 26 Open findings were consolidated into six
deliveries: MT-020 assessment/shortlist (5), MT-021 decision review (5), MT-022
outreach (4), MT-023 review queue (5), dashboard/onboarding duplication (6), and
the candidate-list action bar (1).

The first combined batch implements MT-020-F01/U01/V01/V02/U02. Controlled
skill aliases now match `pytest`, `automated test suites`, and `test automation`
to canonical **Automated testing** while retaining conservative unsafe-near-match
boundaries. The shortlist algorithm advances to v4. The shortlist presents one
compact candidate summary with separate skill and AI signals, concise counts,
collapsed score evidence, compact Matches/Gaps/Verify accordions, collapsed
assessment history, and one primary review action. Successful per-candidate
assessment generation redirects to a focused success summary on the dedicated
review page. Twenty-one findings remain marked Open; proposals and implemented
items awaiting browser retest are tracked separately.

Verification: focused extraction/taxonomy/shortlist/assessment/review coverage
`86 passed`; the complete quality gate passed with `614 passed`, successful
Django system, deployment, static, migration-drift, Ruff, formatting, and
dependency checks. No live AI request ran. Browser acceptance of the combined
MT-020 batch is pending.

The user confirmed the combined MT-020 batch on 2026-09-17. The next combined
batch implements all five Open MT-021 findings. The dedicated assessment page
now uses one compact review workspace with separate AI and skill signals,
review focus, expandable Matches/Gaps/Verify evidence, and an adjacent sticky
decision surface. Approve, Reject, and Revisit are selectable cards with notes
directly below. After saving, the route focuses a **Decision saved** summary
showing the immutable current version and the next valid action: outreach draft
generation after approval or return to the review queue otherwise. The current
decision replaces the empty primary form; **Change decision** explicitly creates
the next version. Decision/assessment history and eligible outreach are
secondary disclosures. Compatible MT-021-U02/U03/C01 proposals were absorbed.
Sixteen findings remain marked Open; proposals and browser-retest items are
tracked separately.

Verification: focused assessment/decision/outreach coverage `48 passed`; the
complete quality gate passed with `616 passed`, successful Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI request ran. Browser acceptance of the combined MT-021 batch is
pending.

The user confirmed the combined MT-021 batch on 2026-09-20. The next combined
batch implements MT-022-U01/U02/C01/V01 and the approved first stage of
MT-022-F01. Recording a safe approval now prepares the outreach email and opens
one composer with the exact recorded recipient, editable subject/body, compact
contact status, and a primary **Open in email app** action. Missing email or
blocked contact records the decision but creates no unusable draft and provides
a correction path. Email-app, copy, and export actions repeat currentness and
contact checks, approve the exact version used, and append an immutable action
record. Email-app handoff uses `mailto:` and never claims provider delivery.
Connected Gmail/Microsoft 365 sending remains proposed. Twelve findings remained
marked Open before browser confirmation.

Verification: focused decision/outreach/demo/lifecycle coverage `52 passed`; the
complete quality gate passed with `619 passed`, successful Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI request ran.

The user confirmed the combined MT-022 batch on 2026-09-20. The next combined
batch implements all five Open MT-023 findings and absorbs compatible MT-023-V02.
The review queue now defaults to a unified **Needs attention** scope combining
pending decisions, changed inputs, and evidence exceptions. A compact four-value
strip prioritizes attention, pending, approved, and total counts. Each queue card
makes attention the dominant workflow state, labels the AI traffic light as a
separate assessment signal, uses saved-state decision wording, and collapses the
full review recommendation. The final safety notice now matches the simplified
email workflow. Seven findings remain marked Open; this batch awaits browser
confirmation.

Verification: focused review/decision/demo coverage `20 passed`; the complete
quality gate passed with `620 passed`, successful Django system, deployment,
static, migration-drift, Ruff, formatting, and dependency checks. No live AI
request ran.

The MT-022 email-app handoff received a compatibility follow-up on 2026-09-21.
Mailto query values now use percent encoding for spaces instead of form-style
plus encoding, preventing Outlook from displaying literal `+` characters while
preserving the exact decoded recipient, subject, body, and audit action.

The user confirmed MT-023 and the Outlook compatibility follow-up on
2026-09-21. The combined dashboard/onboarding batch implements MT-002-V01/V02/
V03, MT-037-U01/C01, and MT-043-V01, and absorbs MT-002-C01. The organization
dashboard now leads with **Add candidates** and **Create vacancy** for both
roles. A single heading badge communicates role; no duplicate metric remains.
Administrator copy explains that administrators can also recruit, while team,
client, and organization settings are clearly optional and use compact actions.
Client metrics link to management only when authorized. One manual-review
finding remains Open: MT-003-V02, the candidate-list action bar.

Verification for this batch is intentionally focused under the user's revised
workflow: dashboard coverage passes with `20 passed`; migration-drift, Ruff, and
formatting checks are run locally, while the user runs the complete quality gate.

The user confirmed the dashboard/onboarding batch on 2026-09-21. The final Open
manual-review finding, MT-003-V02, is now implemented. The Candidates page keeps
**Create candidates from CVs** as its sole primary action and groups quick add,
CSV import, intake history, and pending profile extraction beneath a compact
**More actions** disclosure. All recorded manual-review findings are now either
resolved, implemented pending browser confirmation, or explicitly proposed;
none remain Open.

Verification follows the user's focused workflow: candidate intake, unified
intake, and background-job coverage passes with `43 passed`; migration drift,
focused Ruff linting, and focused formatting checks also pass. The user will run
the complete quality gate locally.

The user confirmed MT-003-V02 on 2026-09-21, closing the approved manual-review
correction pass. `DIR-001` records the agreed product direction: Candidate
Matcher is an AI shortlist engine and recruiter review workspace, with vacancy-
centric intake, reusable organization candidates, deliberate cross-vacancy
reuse, a central ranked shortlist, optional organization BYOK with platform
fallback, and hosted-SaaS delivery. The staged plan is in
`docs/product_direction_plan.md`. No product-direction implementation was made
in this documentation-only checkpoint.

The shortlist edit-refresh follow-up was implemented on 2026-09-27 without a
migration. Confirming a revised requirements version now regenerates the
shortlist immediately when the vacancy is open. Editing a linked candidate's
location does the same for each open vacancy considering that candidate.
Display-only candidate name/contact and vacancy title/client edits do not create
redundant immutable runs because they are not deterministic matching inputs.

The 2026-10-02 browser review of the simplified vacancy flow found that the
single review page was still visually long and uneven. The review is now grouped
into Role, Skills, and Work requirements; optional details use a balanced grid;
the original vacancy is a collapsed bounded preview; and empty saved-rule output
is hidden. No workflow or data behavior changed.

On 2026-10-03 an identical management-consulting vacancy produced different
categories when pasted versus uploaded because separate AI calls classified
general mandatory statements differently. Vacancy extraction now has a
deterministic post-processing boundary: languages are not skills, while
availability, attendance, schedule, motivation, commitment, willingness, and
work-eligibility statements are retained as notes-only Other requirements. The
guard evaluates the complete source sentence, including when the provider emits
only a misleading fragment such as **Consulting profession**. The same source
therefore persists the same categories across both intake methods.

The recordings `matcher-pasted-vac-res.mp4` and
`matcher-uploaded-vac-res.mp4` exposed remaining drift in nice-to-have skills,
certification outcomes, education grouping, summary, and ambiguities. Vacancy
extraction policy v4 now validates source sections, removes course learning
outcomes from applicant skills, removes credentials awarded by the programme,
and reconstructs education requirements from source statements. Each successful
analysis stores a normalized snapshot keyed by organization plus normalized
canonical-source fingerprint. An explicit title line inside the source takes
precedence over a temporary form title, so later equivalent pasted/uploaded input
reuses the snapshot without another AI call. Non-actionable programme-role and
waived-experience ambiguities are removed, including duplicate skill warnings
for phrases routed to Other requirements. Unknown/other role with unknown
seniority is omitted from routine review. Migration `vacancies.0005` adds only the policy,
fingerprint, and snapshot fields to the existing requirement version.

On 2026-10-04 the compact vacancy review gained the same shared eligibility-rule
editor as the full draft page. Recruiters can add a custom rule without leaving
review, inspect existing rules, and use Edit/Delete actions that return to the
same review section. Rule and review-field updates remain draft-only,
tenant-scoped, transactional, and subject to the existing human-review safeguard
for missing candidate facts. No migration was added.

Also on 2026-10-04, vacancy-scoped candidate upload stopped requiring an
administrator to leave the workflow merely to configure the routine applicant
storage reason. The missing-default warning now contains a one-field
administrator form; success stays on upload and removes the warning. Recruiters
retain upload access but cannot change the organization policy. The advanced
retention page accepts only a validated same-host return target and returns to
candidate upload after its policy form is saved. No migration was added.

The same 2026-10-04 manual review simplified the vacancy-intake detail page.
Candidate identity review is now the dominant content. Application provenance,
contact scope, and storage reason remain visible in one compact bordered summary
immediately before profile queuing and the final add action. The ready-row bulk
control toggles between **Select all ready** and **Clear selection**. Vacancy
intake hides the CSV detail mapper, while generic bulk intake retains it. The
repeat-upload disclosure remains **Add more CVs**, with the action renamed
**Add CVs**. No model, service, or migration changed.

On 2026-10-05 profile confirmation was corrected for vacancies that contain no
must-have or nice-to-have skills. Their deterministic shortlist entries may
legitimately have a zero score and an empty `score_breakdown`; the model now
allows that value through migration `matching.0009`. Vacancy-scoped batch
confirmation and its automatic shortlist refresh run in one outer transaction,
preventing partial confirmation if refresh validation fails. The focused
confirmation/shortlist regression set passes with `3 passed`; the full suite was
left for local verification.

On 2026-10-07 the generic candidate-intake vacancy dropdown was restored after
the preceding emergency bundle unintentionally supplied an older intake view.
The view again initializes `CandidateIntakeBatchForm` with the active
organization and its retention policy, so the secure default empty queryset is
replaced by that tenant's open vacancies with confirmed requirements. Focused
coverage verifies the expected vacancy is present and another organization's
vacancy is absent. The unified upload and inline profile-processing workflow is
otherwise unchanged; no migration was added.

On 2026-10-09 the vacancy detail page was reorganized around its primary output:
the ranked shortlist. Candidate results are compact rows showing rank, skill
match, AI-assessment state, and one state-appropriate action; routine rows no
longer spend equal space on role/seniority tie-break signals. Candidate
management, confirmed criteria, original source, lifecycle controls, immutable
history, and deletion remain available in clearly labelled disclosures. The
header keeps only navigation, CV upload, and one **Edit vacancy** action.

That edit action now creates or reuses a correction draft and opens the compact
vacancy-review page. The same form edits the display title, hiring client,
matching criteria, and eligibility rules in one transaction, replacing the
routine split between metadata editing and requirement correction. Existing
specialized routes remain available for compatibility. No model, migration,
matching, privacy, lifecycle, or human-decision behavior changed. Focused
vacancy, shortlist, staleness, eligibility, client, and intake coverage passes
with `157 passed`; Django system checks and focused Ruff checks also pass.

The 2026-10-09 candidate-profile follow-up makes profile confirmation an
exception-focused single-page task. The page leads with conflicts or extraction
questions, shows a compact matching summary, and moves CV evidence, employment,
qualifications, version history, and AI retry into labelled disclosures. Routine
review no longer gives role/seniority classification equal visual priority.
Corrections are embedded on the same page; one **Save corrections and confirm**
action creates an immutable corrected version and confirms it transactionally,
while **Save as draft** remains available. A clean draft uses one **Confirm
profile** action. When the page was opened from a vacancy, successful confirmation
returns to that vacancy after refreshing affected shortlists. No migration or AI
contract changed. Focused candidate extraction, correction, intake, review, and
shortlist coverage passes with `86 passed`.

On 2026-10-10 `MT-051` closed the eligibility enforcement gap. Only active
candidates with a confirmed current profile and a fully passed deterministic
eligibility result enter a newly generated shortlist. Unconfirmed profiles,
unknown eligibility facts, and explicit failures remain linked to the vacancy
in one visible **Needs attention** section with direct profile or eligibility
review actions. Pool reuse remains permitted when contact/privacy checks pass;
profile confirmation is deliberately a separate matching gate.

The same rule is enforced in shortlist generation, direct AI assessment, and
human decision services, so an older URL or background workflow cannot bypass
it. Existing runs use algorithm v7 and therefore become stale, prompting a safe
refresh while preserving immutable history. The candidate-pool and eligibility
pages now state the gate clearly. No migration was added.


### MT-052 — Preserve background profile evidence failure reasons

- **Date:** 2026-10-13
- **Status:** Implemented; browser confirmation pending
- **Problem:** Profile evidence errors were caught as generic application validation.
  The worker printed skipped and intake showed no actionable explanation.
- **Change:** Store only an allow-listed evidence reason, schema area and bounded
  item number in the existing failure code. Intake and job detail explain whether
  the quote was absent from the source or the fact lacked support in its quote.
  The first issue is shown; additional issues may exist. No profile is saved for
  invalid output and no provider response, rejected fact or CV excerpt is stored.
- Job detail links to the existing authorized original-CV attachment endpoint.
  Raw extracted text and rejected AI output remain unavailable in recruiter HTML.
- Existing generic task failures retain their previous label until retried.
  Retry and the one automatic evidence correction limit are unchanged.
- **Manual retest:** Restart web and worker, retry the unchanged failing CV, then
  inspect intake and job detail. If evidence fails again, expect an affected area,
  a specific reason and No profile was saved. Download original CV from the job.
  Successful extraction should still create a reviewable draft.
- No migration. Focused background tests: 10 passed. Full gate recorded below.

Verification: 677 tests passed. Django/system/deployment checks and migration drift passed. The script then found three pre-existing formatting issues in candidates/forms.py, matching/evaluation.py and tests/test_matching_filtering.py. These received formatting-only corrections; repository-wide Ruff lint/format and dependency compatibility checks subsequently passed. No live AI request was run.


### MT-053 — Optional role classification must not block profile extraction

- **Date:** 2026-10-13
- **Status:** Implemented; browser confirmation pending
- **Problem:** A role-family grounding failure rejected an otherwise supported
  profile. The reported CV mixes a Python headline, PHP employment and Django
  skills; rejected provider text is not retained, so the exact chosen quote is
  unknown. PHP Developer is not a reviewed role-taxonomy alias.
- **Change:** Extraction drops only an unsupported role-family classification
  and its evidence, uses unknown, and adds a review ambiguity. The same policy
  runs on the first response and the one permitted correction response. It
  does not infer a replacement role or weaken any skill/employment/other-fact
  validator. Direct profile validation and recruiter corrections remain strict.
- A profile with this ambiguity remains a draft needing individual review;
  batch confirmation does not silently accept it. No migration or toolkit change.
- **Manual retest:** Restart web and worker, retry Nero's unchanged CV. If all
  other facts pass, expect a reviewable draft with Not determined role and a
  role-verification warning. Inspect supported skill/employment evidence and
  confirm individually when correct. A different unsupported fact still blocks
  saving and should produce the MT-052 specific failure message.
- **Focused verification:** 68 tests passed across extraction, background jobs,
  corrections and unified intake. No live AI request ran.

The subsequent supplied Pero CV has no Python Developer headline. A provider-free regression uses that CV text (with equivalent line wrapping), a PHP Developer excerpt and supported Django/Python facts; it saves a draft with unknown role and preserves the supported facts. Verification: 680 full-suite tests plus the additional exact-content CV regression passed. Repository-wide lint/format, Django/deployment checks, migration drift and dependency compatibility passed after correcting fixture line lengths.


### MT-054 — Profile-first candidate overview and vacancy navigation

- **Date:** 2026-10-14
- **Status:** Implemented; browser confirmation pending
- **Approved scope:** Lead candidate overview with the matching profile. Keep
  View candidate for shortlisted candidates on the vacancy page.
- The overview now shows the latest CV's draft/confirmed profile, supported
  summary and skills, ambiguities/conflicts, and one Review and confirm profile
  or View profile action. A newer unprofiled CV gets Prepare profile rather
  than silently displaying an older profile as its result.
- Contact details, source/permissions, CV/profile history, vacancy history and
  deletion management are secondary disclosures. Edit details is now Edit
  contact details. Profile/document links use readable View profile labels.
- Vacancy candidate links retain their source vacancy. Back to vacancy and
  profile confirmation return to that vacancy; contact/source edit save/cancel
  retain this context. The server accepts only a linked, active, same-tenant
  vacancy, ignoring arbitrary IDs. Extraction success/failure also retains
  validated navigation context. No migration, evidence or confirmation change.
- **Manual checks:** Open View candidate from a shortlist: profile comes first
  and Back to vacancy returns correctly. Open a draft's review, confirm it and
  verify vacancy return. Edit/cancel contact and permission settings. Expand CV
  history and download the original. Upload a newer CV and verify Prepare
  profile appears until it has a draft. Repeat on a narrow screen.

Verification: full `uv run python scripts/check.py` passed with 684 tests, Django/deployment checks, static collection, migration drift, repository-wide Ruff lint/format and dependency compatibility. Additional focused navigation checks passed (17 candidate-correction tests). Rendered HTML structure was inspected; screenshot/browser visual verification remains pending because the local browser runtime was unavailable. No live AI request ran.


### MT-055 — Candidate overview spacing and profile action alignment

- **Date:** 2026-10-14
- **Status:** Implemented; browser confirmation pending
- Reviewed matcher-cand-det-fix.png. The profile action touched the first
  disclosure, the summary lacked a container, and collapsed sections had no gaps.
- The matching profile now sits in a bordered card with its action aligned
  beside the heading (stacked on mobile). Skills wrap as individual labels,
  location/availability sit in a separated two-column row, and secondary
  disclosures have a consistent 14px gap and 24px separation from the card.
- Scoped CSS only; navigation, matching, extraction, permissions and confirmation
  behavior are unchanged. No migration.
- **Manual retest:** Hard refresh the candidate overview. Check View profile
  beside the profile heading, space before/between collapsed sections, and
  wrapped skills. Repeat at phone width and expand each secondary section.

Verification: `uv run python scripts/check.py` passed with 684 tests and all system, deployment, static, migration-drift, Ruff and dependency checks. Screenshot reviewed; browser acceptance of the revised layout remains pending.


### MT-056 — Intake extraction recovery, progress and return navigation

- **Date:** 2026-11-27
- **Status:** Implemented; browser confirmation of installed patch pending
- **Browser evidence:** Intake 42 / job 41 showed Arta and Ilir each at three
  attempts, not a single-candidate retry. Both failed skill item 6 grounding.
  Besnik was confirmed but optional role/seniority notes still appeared as
  attention warnings. Intake rows lacked direct exception actions, and profile
  review did not retain intake navigation. No live state or AI calls changed
  during inspection; browser left on the intake.
- Individual failed rows now expose original-CV download, job details and a named
  per-task retry. The bulk action explicitly says Retry all failed extractions
  with its count. Task retry is POST-only, tenant/job scoped and never requeues
  successful/running tasks. Aggregate job exception counts are recalculated,
  preserving sibling failures after an individual retry.
- Progress shows queued/running/finished counts and the candidate, attempt and
  running start time. It reports actual task states, not invented AI percentages
  or internal sub-stages. Existing bounded refresh behavior remains.
- Recognized single-topic role-family/seniority notes are retained as optional
  classification notes, excluded from batch-review blockers and primary warning
  banners. Real ambiguities/conflicts remain actionable. Missing unsupported
  role/seniority classifications become unknown instead of blocking extraction.
- After the sole automatic evidence-repair attempt, when ALL remaining grounding
  issues concern skills and at least one verified skill remains, only the
  unverified skills are omitted. The complete remaining profile must pass the
  unchanged evidence validator. A count-only warning marks the partial draft
  for individual review; it is never batch-ready or auto-confirmed. Other fact
  failures, all-invalid skills, and ambiguity capacity exhaustion still fail.
  No rejected skill wording, quotes, prompts or provider payloads are persisted.
- Profile detail infers the originating same-tenant intake from the exact CV.
  Intake links include a return target; confirmation returns there and confirmed
  profiles retain Back to intake. Vacancy-originated return paths still work.
- No migration, dependency/toolkit upgrade, automatic decision or outreach.

#### Manual retest

1. Restart web and worker and hard refresh Intake 42. Each failed row should have
   its own Retry extraction for [name], original CV and job links. Retry one:
   only that task queues and the other exception remains visible. Retry all:
   all remaining failures queue; successful profiles are reused.
2. Watch queued/running/finished counts and named rows. A completed task is not
   necessarily a successful profile; its final warning/status explains that.
3. Retry unchanged Arta/Ilir CVs. If corrected skills still fail individually,
   expect a verified partial draft with an omitted-skills review warning. If
   other facts fail, expect a specific extraction failure instead.
4. Role/seniority-only notes should not remove a draft from ready profiles.
   Employment-date, omitted-skill or conflicting-location issues still need
   individual review. Check optional classification notes on full profile.
5. Open a profile from intake, confirm after reviewing, and verify intake return.
   Open an already-confirmed profile directly: Back to intake remains available.

Verification: 78 focused checks passed. Full `uv run python scripts/check.py` passed with 690 tests, Django/deployment/static checks, migration drift, Ruff lint/format and dependency compatibility. Browser inspection verified the reported pre-patch behavior; installed-patch browser retest remains pending. No live AI request ran.


### MT-057 — Open the inline correction editor and clarify profile review

- **Date:** 2026-11-27
- **Status:** Implemented; browser acceptance of installed patch pending
- Browser inspection of Ilir profile 71 confirmed a saved draft containing six
  supported skills and a review note about two omitted unverified skills. This
  is not candidate rejection. Intake showed three other ready profiles and one
  confirmed profile. Ilir remains outside the shortlist because his profile is
  not confirmed, not because a rejection decision was made.
- Correct details changed the URL fragment and scrolled to #correct-profile,
  but the details element stayed closed. Manually expanding its summary exposed
  the working form. The browser was left with that editor open and the second
  tab returned to Intake 42. No records, confirmations or AI calls changed.
- A dedicated static script now opens the inline editor, scrolls it into view
  and focuses its first field on link activation, repeated same-fragment clicks,
  direct fragment loads and history/hash navigation. It preserves the query
  string and return-to-intake field.
- Wording now says Review extracted information / Extraction notes, and intake
  says Profile saved before asking for review. The profile page explicitly
  distinguishes confirming recorded facts from vacancy eligibility/hiring.
- Missing certifications or employment preferences are informational, unless
  the vacancy genuinely requires them. Ilir's remote-only/no evening/weekend
  availability is a substantive mismatch with this on-site shift vacancy, but
  its current executable rules contain only an English language requirement.
  Location and shifts are notes-only; they are not claimed as enforced. See
  the separately recorded future-backlog finding for requirement conversion.
- No migration or change to candidate eligibility, confirmation or evidence rules.

#### Manual retest

- Open the ordinary profile URL, select Correct details and verify that the
  fields appear with the first field focused. Close the editor and repeat: the
  same fragment must still reopen it. Open/reload the URL ending #correct-profile
  and verify that the form opens automatically.
- Verify Back to intake remains visible; after reviewing correct facts, manual
  confirmation should preserve the intake return path. No change is needed to
  a fact that is already correctly supported by the CV.

Verification: all 690 tests passed along with Django/deployment/static and migration checks. The quality script then found one long UI-message line; after splitting that literal without changing its value, repository-wide lint/format and dependency checks passed. Node smoke checks executed the actual editor script for initial fragment loads, ordinary/repeated clicks and hash/history navigation. The live pre-patch bug was reproduced in the connected browser; installed-patch browser confirmation remains pending.


### MT-058 — CEFR minimums and hotel reception scoring

- **Date:** 2026-11-27
- **Status:** Implemented; installed-patch browser retest pending
- **Problem:** Language eligibility used exact text equality. A saved requirement
  English at B2 level or higher could not match a confirmed English C1 fact.
- The evaluator now parses supported explicit language/minimum-level wording,
  matches the language name, then compares A1 < A2 < B1 < B2 < C1 < C2.
  B2, C1 and C2 pass a B2 minimum; a stated A1/A2/B1 fails that rule.
- Missing language, vague proficiency (including working knowledge/fluent),
  multiple conflicting levels and unsupported combined requirements remain
  unknown for recruiter review. German C1 cannot satisfy English B2.
- Existing free-text language rules and confirmed profiles are evaluated without
  rewriting immutable history or making AI requests. Non-CEFR rules retain their
  existing exact-match behavior. Evidence and actual/minimum levels remain
  inspectable. Only confirmed profiles supply matching facts.
- Shortlist algorithm v8 marks older runs stale so Update shortlist applies the
  corrected eligibility policy. No migration, new AI call or candidate rejection
  decision is introduced. Other eligibility requirements still apply.

#### Manual retest

1. Apply the patch, restart web and worker, and refresh the vacancy. Confirm the
   relevant profiles if still drafts. Use Update shortlist for the old run.
2. Inspect the eligibility report: confirmed English C1/C2 and B2 should pass
   the English B2 minimum; A2 should fail. Working knowledge should need review.
3. Verify expected wording and CV evidence stay visible. A language pass does
   not override other missing/failed rules or an unconfirmed profile.


The same manual review found a scoring mismatch between saved hotel reception
experience / hotel front-desk experience requirements and Hotel reception CV
skills. Controlled hotel-specific aliases now resolve these labels to one skill
identity at creation and comparison time. Existing saved requirement records are
not rewritten. Duplicate synonym requirements contribute one weight; original
source wording/evidence remain inspectable. Generic Reception, Front desk,
medical reception and retail customer service remain distinct. No years of
experience or hospitality skill is inferred from unrelated customer service.
Algorithm v8 covers this correction together with the CEFR fix.

Additional manual check: after Update shortlist, inspect score evidence. A saved
Hotel reception skill should match the hotel reception/front-desk requirement.
Synonymous requirements should not contribute duplicate score rows. Nice-to-have
skills and other eligibility rules retain their own contributions.

Final combined verification: full `uv run python scripts/check.py` passed with 720 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Focused suites covered CEFR thresholds, scoring, staleness and canonical skills; dedicated cases verified both newly normalized and legacy saved hotel requirement rows without rewriting the legacy rows. No live AI request or recruitment record change ran. Installed-patch browser acceptance remains pending.


### MT-059 — Live job progress and vacancy-scoped candidate reviews

- **Date:** 2026-11-28
- **Status:** Implemented; installed-patch browser retest pending
- **Approved user direction:** Keep Reviews in the navbar as an organization
  queue with a vacancy filter; expose the same filtered queue from vacancy and
  assessment-job pages. Show ongoing assessment work with automatic job refresh.
- Job detail now refreshes at four-second intervals while actual work remains
  queued/running. It shows finished/total counts and per-candidate running text
  with start time; running assessments no longer say Waiting for worker.
  Terminal pages stop refreshing. Hidden tabs, text selection and open details
  postpone refresh, and form submission cancels the timer. This performs only
  authenticated status reads, not AI requests or processing in the web server.
- Assessment job scope resolves its same-organization match run/vacancy. Back to
  vacancy and Review candidates links lead to that vacancy; review can start on
  completed candidates while other tasks continue. Profile-job intake links
  remain available.
- Reviews accepts a validated vacancy query parameter. Counts, assessments and
  related draft-profile exceptions are scoped together before queue construction.
  Scope tabs and pagination retain the selection, and the dropdown offers only
  non-deleted vacancies in the current organization, with client labels.
  Invalid, deleted or cross-tenant filter IDs return 404. Navbar Reviews remains
  unfiltered by default.
- Vacancy and assessment-job Review candidates links open the vacancy's pending
  decisions. Assessment detail returns to that vacancy queue. Saving a decision
  advances only to a current pending candidate from the same vacancy, then
  returns to the vacancy when finished; it cannot jump to another vacancy.
- One shared review service provides these views; no duplicate review records,
  assessment reruns, automatic decisions or outreach are introduced. No migration.

#### Manual retest

1. Queue whole-shortlist assessment with the worker running. Keep job detail
   open: expect changing queued/running/finished counts, named active candidates
   and elapsed time. After completion, automatic refresh stops. Retry remains
   explicit and successful results remain reusable.
2. Open Review candidates from the job and vacancy: each must select only that
   vacancy. Switch Exceptions / Decision pending / Completed and change pages;
   the vacancy filter must remain selected.
3. Open navbar Reviews, select another vacancy, then All vacancies. Counts and
   profile exceptions should follow the filter. Check two different vacancies
   and a narrow screen.
4. Save a decision while another vacancy has pending work. The next candidate
   must be from the original vacancy; its review queue backlink stays scoped.

Verification: full `uv run python scripts/check.py` passed with 723 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. JavaScript smoke checks covered refresh, terminal states, hidden tabs, selected text and form submission. Installed-patch browser acceptance remains pending. No migration is required.


### MT-060 — Latest candidate assessment per vacancy

The Reviews queue now selects the newest completed assessment per candidate and
vacancy across all shortlist runs and requirement versions. Previously it selected
one per shortlist entry, so rebuilding a shortlist left duplicate candidate rows.
Selection uses assessment creation time with ID as a deterministic tie-breaker;
entry-local version numbers cannot rank assessments across different runs.
Counts, filters and next-review navigation use this consolidated queue. A candidate
assessed for separate vacancies still appears once for each vacancy. Starting a
new run without a completed assessment retains the previous available result.
Historical assessments and recruiter decisions are retained; no database migration
or data deletion is required.

Manual retest: assess the same candidate again after generating a new shortlist
for the same vacancy. Reviews should show only the newest assessment and count
the candidate once. Check organization-wide and vacancy-filtered views. A different
vacancy should retain its separate assessment. Earlier assessment URLs remain
accessible. Installed-patch browser verification remains pending.

Verification: full `uv run python scripts/check.py` passed with 724 tests, system/deployment/static checks, migration-drift detection, Ruff and dependency checks. Focused review/decision tests: 25 passed. Browser retest remains pending.


### MT-061 — Review candidates from the vacancy

The shortlist AI action returns to the vacancy instead of the job detail page.
The vacancy shows durable assessment progress for its current shortlist run,
updates the shortlist section every four seconds while tasks remain active,
and presents each assessment as soon as it is saved. Candidate cards distinguish
queued, running, failed/needs-attention, ready for decision and reviewed states.
Reviewed candidates offer View review. Processing details links to the existing
job screen for failures, retries and audit details. Navbar Reviews remains the
cross-vacancy queue. No email behavior changes in this patch.

Updates replace only the shortlist section; vacancy editing elsewhere is retained.
Polling pauses in hidden tabs, during shortlist focus, expanded score details or
text selection, and stops for terminal tasks. Network errors preserve visible
results and retry later. Polling is read-only and never starts AI work.

Existing decision navigation continues to the next pending, unchanged assessment
within the same vacancy and returns to that vacancy when none remain. The review
detail includes Back to vacancy. No migration is required.

Manual acceptance (pending installed-patch browser check): start Assess shortlist
with AI from a vacancy; remain there, watch waiting/running/completed states and
review a ready candidate without visiting Jobs or Reviews. Make each decision;
the next pending review should open, with the final decision returning to the
vacancy and the reviewed cards showing their saved decisions. For failed tasks,
open Processing details and retries, retry there, then return to the vacancy.
Confirm an open vacancy edit form retains its values during progress updates.

Verification: `uv run python scripts/check.py` passed Django/deployment/static and migration checks and all 726 tests. It then flagged one long redirect line; after splitting that expression without a behavior change, repository-wide Ruff lint/format and dependency checks passed. Focused background/review/decision suites passed 39 tests. Eight progress-script scenarios passed (active, terminal, hidden, expanded details, focus, selection, submit and network failure). Installed-patch browser acceptance remains pending.


### MT-062 — Decision validation beside the action

Invalid decision submissions render the existing review workspace with the bound
form. Missing reject/revisit reasons appear beside the note field with alert
semantics. The page focuses and scrolls to the decision section; entered notes
are preserved, and a Change decision disclosure stays open after validation
errors. Service validation errors also appear within the decision section.
Validation does not save a decision or advance to another candidate.

The redundant global Decision version ... recorded as ... banner is removed.
The final Review complete for the current candidate list message remains, as
does the existing previous-decision confirmation on the next candidate. No
email, matching policy or schema changes.

Manual acceptance (pending browser retest): Reject and Revisit later with no
reason should show the error inside Your decision without scrolling to the top.
Enter a reason and submit to continue. Try an invalid change to an existing
decision and verify its editor remains open with entered text preserved. After
the last decision, the vacancy should show only the review-complete notice.

Verification: full `uv run python scripts/check.py` passed with 727 tests, Django/deployment/static checks, migration drift, Ruff lint/format and dependency compatibility. Installed-patch browser retest remains pending. No migration required.


### MT-063 — Vacancy candidate status tabs and decisions across shortlist runs

Approved scope: step one of the vacancy review/email plan only. The main vacancy
workspace now uses To review (default), Approved, Revisit later and Rejected
candidate tabs with counts. These are vacancy-specific decisions, not global
candidate statuses. Existing collapsed vacancy management/details remain below.
Finished assessment progress is a compact line; live/failure progress retains its
callout. Decided candidates are retained even when outside a later ranked top-N.

Immutable decisions now store fingerprints of the candidate and confirmed
requirements reviewed. Rebuilding a shortlist, adding another CV, or changing
relative rank does not invalidate an unchanged candidate's decision. Assessment
batches omit candidates with current decisions. Changed candidate facts,
confirmed requirements or a newly generated assessment return that candidate to
To review with the previous decision and assessment still accessible. Old
assessment URLs cannot record decisions when a newer assessment exists for the
same candidate/vacancy. Changing an unchanged historical decision remains possible
when only other candidates were added. Navbar Reviews uses the same currentness
boundary and does not falsely report roster-only changes as changed evidence for
an already decided candidate. No historical assessment/decision is copied/deleted.

Migration 0010 adds the two immutable signature fields. It freezes the v3 hashing
implementation and backfills existing decisions only if the original run's
candidate roster (using association timestamps), facts and requirement signature
can still be verified against its recorded hashes. Unverifiable legacy decisions
remain stored and visibly require review; signatures are never guessed. Run
`uv run python manage.py migrate` before using this patch. No AI/provider calls
run during migration. Email preparation/sending remains deferred until this
step is confirmed.

Manual acceptance (installed-patch browser retest pending): decide candidates as
approved/rejected/revisit; they leave To review and appear in their status tab.
Add and confirm another CV; prior decisions/counts persist, and Assess shortlist
queues only candidates without a current decision. Review the new candidate and
return to the vacancy. Change an existing profile or confirm new requirements;
that candidate returns to To review labelled Changed since decision, with a link
to their previous decision. A new assessment and decision replace the active
review state without deleting history. Check both desktop and narrow widths;
tabs should wrap without introducing a sidebar or horizontal page scrolling.

Verification: full `uv run python scripts/check.py` passed with 734 tests, Django/deployment/static checks, migration drift, repository-wide Ruff lint/format and dependency compatibility. Seven dedicated regressions passed for all decision types, new-CV assessment scoping, changed candidate/requirements, decided candidates outside the latest shortlist and safe legacy migration behavior. Installed-patch browser acceptance remains pending.


### MT-064 — Current shortlist ranks and previous-decision spacing

Vacancy candidate rows explicitly distinguish entries in the current shortlist
from decisions retained only from history. Current entries show their actual rank
in every status tab, including candidates returned to review after changed inputs.
History-only rows show no old rank. Changed-since-decision status uses Previously
approved/rejected/marked for revisit, with View previous decision on a separate,
spaced line. This is presentation only; no scoring, decisions or schema changes.

Manual retest (browser pending): change requirements after deciding candidates;
all returned candidates in the new shortlist should show current rank badges,
just like new CVs. Previous-decision links should start on their own line. A
candidate retained only from an older shortlist must have no rank badge.

Verification: full `uv run python scripts/check.py` passed with 734 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Existing regressions now verify returned candidates show current ranks and history-only entries omit old ranks. Installed-patch browser verification remains pending. No migration required.


### MT-065 — Vacancy email preparation after decisions

Approved next step: individual and bulk preparation/review of email drafts.
Provider sending/delivery integration remains deferred. Vacancy candidate status
tabs now offer Prepare emails and per-decided-candidate Prepare email links.
The optional Last reviewed link on the next assessment (or final vacancy return)
opens that candidate's email selection without interrupting default next-review
navigation. It does not generate anything on GET or change a decision.

The vacancy email workspace groups candidates by decision, shows contact and
current-decision blockers, supports selecting up to 50 eligible candidates and
shared candidate-facing guidance (1,000 characters) plus an optional revisit
follow-up date. Internal recruiter decision notes are never included in prompts.
Purpose stays tied to the exact current decision: approved next steps, rejection,
or revisit status/clarification. Existing current-decision drafts are not
regenerated; earlier-decision emails are visibly flagged before another draft.

A durable vacancy_email_batch workflow uses the existing worker, leases,
provider isolation and per-target retries. The operations migration adds vacancy
scope, review-decision targets, email-draft results and preparation_options for
the bounded shared guidance. Queueing serializes on the organization, validates
the whole selection before creating tasks, and rejects blocked/foreign/duplicate
selections. Workers recheck current decisions, authorization, recipient presence
and contact permissions before generating each draft. A superseded decision or
withdrawn contact becomes an isolated needs-attention task. Existing drafts are
reused by workers. No draft is approved or sent by batch preparation.

The list shows Not prepared, Preparing, Draft, Ready for email app, Blocked or
Preparation needs attention. Recorded copy/export/email-app actions are labelled
Used externally — delivery unconfirmed, never Sent. Draft review retains exact
recipient/body editing, final approval/contact checks, and existing email-app,
copy/export actions. Back to vacancy emails returns to the batch list. Polling
stops on terminal work and pauses permanently when selecting/editing to protect
form state; an explicit Refresh email status link remains available.

Run `uv run python manage.py migrate` before restarting server and worker.
No provider calls run in migrations. Shared options stay tenant-owned under the
existing completed-job retention/purge workflow; no candidate notes or provider
responses are logged. Production sending, provider configuration, delivery
tracking and bulk-send approval remain the next separately confirmed step.

Manual acceptance (installed-patch browser retest pending): decide a candidate,
continue to the next review and optionally use Last reviewed / Prepare email.
On the vacancy open Prepare emails; filter a decision group, select candidates,
add candidate-facing details, and prepare drafts. Watch statuses; inspect, edit
and approve each exact message individually. Existing drafts should remain
available without duplicate generation. Check contact-withdrawn/missing-email
rows, worker retries, and changed decisions after queueing. Confirm no messages
are reported as sent and no candidate mail is sent by preparation.

Verification: full `uv run python scripts/check.py` passed with 739 tests and all Django/deployment/static, migration-drift, Ruff and dependency checks. The five dedicated email-preparation regressions passed again with shared-guidance/internal-note prompt assertions. Six JavaScript selection/progress scenarios passed. All AI tests used fake gateways; no real mail was sent. Installed-patch browser acceptance remains pending.


### MT-066 — Visible email follow-up, access diagnostics and instant review filter

The after-decision email option is now a compact fixed bottom action bar on the
next assessment and vacancy return: saved candidate name, Prepare email, Vacancy
emails and Later. It replaces both the top-only saved-decision callout and the
separate Last reviewed paragraph. No modal interrupts next-review navigation.
Main content has bottom clearance and narrow layouts wrap; Later hides the bar
for that decision in browser session storage, with an in-page fallback when
storage is unavailable. No approval or email is generated by the reminder.

Reviews vacancy selection now submits immediately on change while preserving
scope and resetting pagination. A noscript Filter reviews button remains for
non-JavaScript clients.

Investigated the misleading Recruiter access is no longer active email error.
The current MT-065 worker explicitly dispatches review-decision email targets;
its real worker tests pass. Before MT-065, dispatch used a generic non-CV branch
that interpreted every target as a shortlist entry. An old continuously running
worker can therefore treat a decision ID as an unrelated entry ID, causing an
object permission failure (or wrong-workflow work) while direct web preparation
works. This is a supported deployment explanation, not live confirmation of the
user's process state. Workers must be restarted after installing workflow code.

PermissionDenied handling now distinguishes a revoked user/organization
membership from an object/target check when the actor still has access. Existing
email job access failures are presented with the current membership context and
worker restart/retry guidance. Actual inactive membership still blocks work;
no permission check is bypassed. No migration or automatic retries are added.

After applying: stop ALL old worker terminals with Ctrl+C, then start
`uv run python manage.py run_background_worker` in a fresh terminal. Restart the
web server too. Open failed email preparation jobs and explicitly retry the
failed tasks; successful drafts remain reusable. If access failures persist with
the freshly started worker, inspect the new target-access diagnostic rather than
assuming the recruiter membership was revoked.

Manual acceptance (browser pending): record a decision while scrolled down;
the bottom reminder for the previous candidate should remain visible on the next
review. Use Prepare email or Later; verify dismissal persists for that decision.
Change the Reviews vacancy dropdown and verify the list changes without Filter.
Restart worker and retry existing failed email tasks. Actual membership revocation
must continue to block background preparation. No real email sending is added.

Verification: full `uv run python scripts/check.py` passed with 741 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Focused suites passed 47 tests; four JavaScript filter/reminder cases passed (normal display, prior dismissal, unavailable storage and no reminder). Live installed-patch browser verification and user worker restart/retry remain pending. No migration required.


### MT-067 — Decision email dialog and eligibility/history separation

Replace MT-066's bottom bar with a native modal dialog after a saved decision:
Email [candidate]? offers Prepare email or Continue reviewing (default focus).
Escape/Continue dismiss it; choosing Prepare opens the scoped email workspace
without generating or sending anything automatically. Browser session storage
remembers that exact decision's dismissal. A new decision prompts again. Native
closed dialogs stay hidden even before CSS loads, and a noscript link is the
fallback. Stylesheet and review-interaction asset URLs are versioned to avoid
stale cached assets rendering new UI as ordinary footer text.

Fix the vacancy duplication of an excluded candidate with a previous decision.
MT-063 retained historical decisions outside top-N, but changed historical rows
were also appended to To review even when live eligibility excluded them. Live
profile/eligibility attention now takes precedence over all scored/status rows.
The candidate appears once in Needs attention with an explicitly historical
previous-decision link. Unchanged eligible historical decisions outside top-N
remain in their decision tab. No eligibility/scoring rule or human decision is
changed, and unknown eligibility is not treated as a recruiter rejection.

Review eligibility now carries ?candidate=<id>#candidate-<id>. The authorized
vacancy report locates that candidate within its own evaluated results, selects
the correct 25-row page, focuses and scrolls to the card, and highlights it.
Unknown or out-of-scope IDs reveal nothing and do not create a focus target.

Manual acceptance (installed-patch browser check pending): make a new decision;
check the named email dialog, Continue, Escape and Prepare email. Confirm no
footer bar remains and no email is automatically created. On the vacancy, an
ineligible candidate with a prior decision should appear only in eligibility
attention, with View previous decision (historical). Click Review eligibility
and verify that exact card is focused/highlighted, including candidates beyond
the first page. No migration is required.

Verification: full `uv run python scripts/check.py` passed with 743 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Focused suites passed 72 tests. Six JavaScript cases verified modal opening/dismissal/Escape/preparation, storage fallback, immediate vacancy filtering and candidate focus. Installed-patch browser confirmation remains pending. No migration required.


### MT-068 — Candidate-name focus and finished-review email choice

Next-review redirects now target #assessment-review-title, not the lower
assessment summary. The new candidate name is programmatically focusable on
next-review navigation. Review interactions focus and scroll to the name before
the dialog and again when it closes, so Continue/Escape leaves the next
candidate's identity visible instead of preserving a lower scroll position.

After the last available review, the session records a finished-review marker
for that exact saved decision. The vacancy dialog says Finished reviewing and
offers Finish reviewing (close dialog on vacancy) or Prepare emails (the whole
vacancy email workspace, without a single-candidate preselection). Intermediate
reviews retain the individual Prepare email / Continue reviewing choice. A
subsequent decision with a next review clears the finished marker. No automatic
email generation or forced transition to emails is introduced.

Rearrange the vacancy candidate toolbar: status tabs on the left, one Prepare
emails action on the right, wrapping on narrow screens and shown only after a
decision exists. Remove the redundant per-candidate Prepare email links and the
separate explanatory email-action paragraph. Individual preparation remains in
the after-decision dialog; the workspace supports selecting individuals later.
Completed assessment copy no longer promises only a return to the vacancy.
Versioned assets advance to MT-068. No schema migration is required.

Manual acceptance (browser pending): decide one candidate and dismiss the dialog
on the next review; the next candidate's name must be visible. Finish the final
review; verify Finish reviewing closes onto the vacancy and Prepare emails opens
the full email list. Verify the vacancy tabs and Prepare emails share a toolbar
and candidate rows no longer repeat individual email links.

Verification: full `uv run python scripts/check.py` passed with 744 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Regression assertions cover next-review heading targeting, completion labels, full-list email navigation and toolbar cleanup. Three JavaScript cases verify name focus before the dialog and restoration after closing, plus finished-vacancy and previously dismissed states. Installed-patch browser confirmation remains pending. No migration required.


### MT-069 — Stay on saved candidate until dialog choice; exclusive review states

Saving a recruiter decision now uses a same-assessment POST/redirect/GET with
?decision=<saved version>. The underlying page remains that saved candidate.
No next-candidate or vacancy navigation happens before the dialog choice. The
GET verifies the current saved version and derives a tenant/vacancy-scoped next
pending unchanged assessment. Continue reviewing is an explicit link to that
assessment's name heading; Finish reviewing explicitly links to the vacancy.
Prepare email links to the saved candidate's email selection; the final Prepare
emails option opens the full vacancy list. Escape closes the dialog on the saved
candidate. The visible saved-decision panel retains the same links for dismissed
dialogs/non-JavaScript use. No browser session URL is trusted for navigation.
Old persistent after-decision prompts on unrelated vacancy/next-review pages are
removed; the dialog belongs only to the just-saved current assessment/version.

Review tabs are exclusive active states: Exceptions, Routine review (formerly
Decision pending), and Completed. Existing gaps or uncertainty alone do not
reactivate a current approved/rejected/revisit decision. Changed matching inputs
or a pending profile exception make that decision historical in review state,
remove it from Completed/approval totals and place it in Exceptions. Exceptions
are excluded from Routine review counts/results. A profile exception suppresses
the redundant assessment exception card for the same candidate. Immutable
previous decisions remain stored and accessible; no decision record is deleted
or automatically changed. Organization-wide candidates may still appear once
per different vacancy as separate legitimate review contexts.

Manual acceptance (browser pending): save a decision while on candidate A; the
dialog must overlay A, not B. Continue opens B at the name. Prepare opens A's
email selection. After the last review, Finish opens vacancy and Prepare emails
opens the whole email list. Escape stays on A with continuation links visible.
Approve a candidate with known gaps; verify Completed only. Change profile or
requirements; verify Exceptions only, with old decision history retained.
Check a candidate with a draft-profile exception appears once in Exceptions.
Asset version advances to MT-069. No migration or email sending is introduced.

Verification: full `uv run python scripts/check.py` passed with 746 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Focused decision/queue/background checks passed 43 tests. Four modal JavaScript cases verified that initial display and Escape never navigate, with explicit continuation/email links owning navigation. Installed-patch browser confirmation remains pending. No migration required.


### MT-070 — Reviews email entry and historical-only outdated drafts

Reviews now includes a single Prepare emails header action. With a vacancy
selected it opens that vacancy's email workspace directly. The organization-wide
view opens a tenant-scoped vacancy chooser listing active vacancies with saved
decisions. Candidate rows do not repeat individual email links.

The email workspace now separates active preparation from history using both the
stored decision-currentness fingerprints and live outreach/eligibility checks.
A decision made before changed requirements/profile/eligibility no longer feeds
the active email table, decision-group counts, selectable preparation candidates
or worker preparation rows. Existing drafts for those decisions are retained in
a collapsed Previous emails — historical only section, with explicit historical
links. Contact-permission/missing-recipient blockers for otherwise current
decisions remain active actionable blockers rather than historical decisions.

Historical draft detail is explicitly labelled not available for use; an old
approval badge no longer presents it as currently approved. Existing generation,
final-approval and external-use services still validate current decisions and
eligibility, so old approved drafts cannot be opened/copied/exported under an
outdated decision. No draft or human decision is deleted or automatically
reclassified, and no new message is generated or sent by these views.

Manual acceptance (browser pending): from global Reviews click Prepare emails
and choose a vacancy; from filtered Reviews verify the direct scoped link.
Prepare/approve a draft, change requirements so its candidate is no longer
eligible, then open vacancy emails. The candidate must be absent from active
preparation and counts; their old draft should appear only in collapsed history.
Open it and verify the Historical email / unavailable notice and blocked use.
No migration required.

Verification: full `uv run python scripts/check.py` passed with 748 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Nine dedicated email preparation regressions passed, including old approved draft becoming historical after a newly failing eligibility rule, blocked external use, scoped Reviews email entry and tenant-isolated vacancy chooser. Installed-patch browser acceptance remains pending. No migration required.


### MT-071 — Candidate pool More actions dismissal

The existing account-menu outside-click/Escape behavior now also applies to the
candidate pool More actions disclosure. Clicking inside preserves native links
and form behavior; clicking outside closes it. Escape closes it and returns focus
to its summary. Clicking the summary still toggles normally. Its script URL is
versioned to avoid retaining the old selector in browser cache. No migration or
email behavior change.

Manual retest (browser pending): open More actions, click elsewhere on the page,
and verify it closes. Reopen and press Escape; focus should return to More
actions. Verify Quick add/import/history links and the extraction form continue
to work, and the account menu retains the same dismissal behavior.

Email sending options discussed separately: SMTP via a configured mail server,
Microsoft Graph for connected Outlook/Microsoft 365 accounts, Gmail API for
connected Google accounts, or a dedicated delivery API such as Resend. Provider
selection/configuration and direct or bulk sending remain unimplemented pending
the user's choice; existing email-app/manual handoff remains unchanged.

Verification: full `uv run python scripts/check.py` passed with 748 tests and all system/deployment/static, migration-drift, Ruff and dependency checks. Five JavaScript dismissal cases passed: outside click, inside click, Escape/focus restoration, unrelated key and already-closed menu. Installed-patch browser acceptance remains pending. No migration required.


## MT-072 — Gmail local self-test (2026-12-03)

User selected Gmail and created Web OAuth credentials. Implemented the approved
first test only: development opt-in `/organizations/<slug>/emails/gmail-test/`,
session/user/organization-bound OAuth state with PKCE and ten-minute expiry,
verified Google email identity, encrypted short-lived access token in database
session, and explicit fixed-message self-send. Callback is
`http://127.0.0.1:8000/integrations/gmail/callback/`. No candidate data is used;
connecting never sends. No refresh token is retained, no candidate/bulk send or
shared sender settings are enabled, and production always returns 404. No
provider secrets are included in this patch. See `docs/gmail_test_setup.md` for
local `.env`, Google Data Access/test user/callback configuration and retest.
The local smoke test consumes its send action before I/O, never automatically
retries, and distinguishes provider acceptance from inbox delivery. Concurrent
production sending/idempotency remains future work. No schema migration.

Verification: provider-free focused coverage added; full gate result recorded
below. Live OAuth consent and self-email receipt require the user's private
credentials on their local installation and are pending.

Full `uv run python scripts/check.py` passed: 759 tests, Django/system/deployment/static, migration drift, Ruff and dependency compatibility. Real OAuth library PKCE URL smoke check also passed without network. Live Gmail connection/inbox retest pending.


## MT-073 — Safe Gmail connection diagnostics (2026-12-03)

Local Google redirect now reaches the callback, but MT-072 hid every failure
behind one generic message. Added fixed, non-sensitive diagnostic categories for
OAuth client/code/redirect rejection, changed scopes, network or HTTP failures,
unverified identity and unexpected failures by stage. Never expose exception
text, response body, authorization code, token, client secret or email address.
No permission relaxation, candidate sending or credential change. This patch
identifies the failing stage; the root cause of the user's live failure remains
unconfirmed until their next connection attempt. Retry through Connect Gmail,
not browser Back/refresh of the consumed callback. No migration/dependency change.

Verification: full `uv run python scripts/check.py` passed with 760 tests and all Django, deployment/static, migration, Ruff and dependency checks. Live connection diagnostic pending user retest.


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
