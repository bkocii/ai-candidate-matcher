# Architecture

## Boundary

The Django application owns users, organizations, clients, candidates, vacancies, files, permissions, matching workflow, reviews, outreach drafts, auditing, and persistence.

Python AI Toolkit owns provider-independent AI requests, structured response validation, retries, provider integration, and available request metadata.

The application must not depend directly on an OpenAI or other provider SDK outside a deliberately isolated adapter.

## Initial stack

- Python 3.11 or newer, constrained by dependency compatibility.
- Django web application.
- PostgreSQL as the production database.
- SQLite may be used only for early local development and fast unit tests.
- Server-rendered Django templates for the MVP.
- Python AI Toolkit v1.0.0 through its Django integration.
- Background task processing is introduced when batch parsing or assessment would otherwise block requests.
- Private file storage with a replaceable storage backend.

Exact dependency versions will be selected during `FOUND-001` and recorded in the lock or project configuration.

## Production topology

The MVP reference deployment is one Linux application host with Gunicorn behind
an HTTPS Nginx reverse proxy, PostgreSQL, and persistent private filesystem
storage. The web service, continuous durable worker, and daily retention-review
timer are separately supervised by systemd. The worker uses the same locked
release, production environment, PostgreSQL database, and private storage as the
web process; it does not run inside a web worker.

Nginx serves only collected static assets. There is deliberately no public media
route: candidate documents continue through the authenticated, tenant-scoped,
integrity-checked Django attachment view. The proxy must overwrite
`X-Forwarded-Proto` before Django is configured to trust it.

Production configuration fails closed without explicit PostgreSQL credentials
and an absolute persistent media root separate from static assets. The
`check_production` command combines Django deployment checks with a real
PostgreSQL query, migration-plan verification, collected project CSS, and a
private-storage save/read/delete round trip. Content-free liveness and readiness
endpoints support supervision; readiness performs only `SELECT 1` and returns a
generic HTTP 503 on database failure.

Deployment, monitoring, paired database/private-media backups, isolated restore
drills, upgrades, rollback boundaries, and the reference Nginx/systemd artifacts
are documented in `docs/deployment.md` and `deploy/`. These controls complete
Sprint 6 but do not satisfy the later evaluation or privacy/security release
gates by themselves.

The approved delivery direction remains a platform-operated hosted web
application. Clients receive an organization workspace on the platform domain;
they do not need to operate a server or own a domain. Shared multi-tenant hosting
is the default target, with a dedicated hosted instance reserved as a later
option for clients with stricter requirements. See
`docs/product_direction_plan.md`.

The product experience is intentionally AI-first and low-interaction. Bulk and
background services should perform repetitive extraction, evidence linking,
matching, ranking, and exception detection. Server-side boundaries must still
enforce tenant isolation, grounded evidence, deliberate cross-vacancy reuse,
contact permission, currentness, and human final decisions even when the UI
combines or removes routine steps.

## Application modules

### accounts

Authentication, explicit platform-owner capability, organization membership,
and recruiter/admin roles. Platform ownership is separate from Django staff,
superuser, and tenant membership state.

### organizations

Organization settings and optional agency client companies, including the
administrator-only normal-workspace management surface.

### candidates

Candidate records, reviewed bulk-intake staging, uploaded documents,
consent/lawful-source metadata, structured profiles, and retention state.

Candidate identity and confirmed profile data remain organization-owned and
reusable. The revised vacancy-centric workflow must represent consideration for
a vacancy separately from the reusable candidate and preserve the original
vacancy, optional hiring client, intake batch, source, and later reuse history.
`FLOW-001` adds `CandidateVacancyConsideration` as the vacancy-specific
application record and an optional vacancy link on `CandidateIntakeBatch`.
Candidate identity and profiles remain organization-owned. An exact document or
unambiguous active identity may be reused, but fuzzy, conflicting, or inactive
matches are not silently merged.

`FLOW-002` makes `CandidateVacancyConsideration` the population boundary for a
vacancy. Vacancy detail and candidate-list pages, deterministic evaluation, and
shortlist generation share that explicit association rule. The organization
candidate pool remains separately accessible and does not enter matching until
an association exists.

`FLOW-003` adds that explicit reuse action. `CandidateVacancyConsideration.origin`
distinguishes an uploaded vacancy application from a deliberate candidate-pool
addition. Its source is a foreign key so the same original permitted source can
support more than one explicit vacancy consideration without copying privacy
records. Pool addition is transactional and rechecks organization ownership,
open-vacancy state, active candidate state, duplicates, lawful basis, consent
when it is the selected basis, and **Future roles allowed**. Actor and timestamp
remain on the consideration. It creates no candidate, source, document,
shortlist, assessment, decision, or outreach record automatically.

Routine vacancy intake removes the visible shared source/privacy form. The
server records vacancy, optional client, batch, file provenance, a generated
**CV received for [vacancy]** source label, and **This vacancy only** contact
scope. That scope permits application-related contact for the linked vacancy but
does not assert consent or future-role permission. The lawful basis comes from
an organization-approved administrator/onboarding policy, never AI inference;
a missing policy remains an explicit privacy-review state. Candidate/source/CV
review dates will inherit the approved candidate-retention calculation in
`RET-001`; they remain blank rather than borrowing unrelated operational cleanup
durations. Record-level exceptions remain editable through existing privacy
controls.

The candidate-pool and vacancy entry routes render the same intake-start
template. The general route supplies an organization-scoped choice of open
vacancies with confirmed requirements. Server-side form cleaning, not browser
state, replaces submitted pool metadata with the fixed vacancy source, policy,
unknown consent, and restricted contact values whenever a vacancy is selected.
The legacy exact CSV mapping service remains available internally, but its
optional form is removed from routine CV review.

The intake detail surface is also the recruiter-facing projection of profile
background work. It derives the latest tenant-scoped candidate-profile job from
the batch's accepted documents, renders processing/ready/attention/confirmed
states, and performs bounded browser refreshes only while processing remains.
Collapsed previews use saved evidence-validated drafts; raw prompts/responses
are not exposed. Retry remains the durable job service and returns to the
originating intake. The worker remains a separate continuously supervised
process, and profile confirmation remains an explicit POST boundary.

### vacancies

Vacancy descriptions, extracted requirements, recruiter corrections, and lifecycle status.

Routine CV intake should begin from a vacancy. Vacancy views should default to
candidates deliberately associated with that vacancy and expose the wider
organization pool only through a separate reuse action.

`VAC-001` composes vacancy creation, AI extraction, compact review, and
confirm/open services behind one routine path. Input is exactly one source:
pasted text or one bounded PDF, DOCX, or UTF-8 TXT upload. It generalizes the
hardened document validation and text-extraction boundary rather than routing
vacancy files through candidate models. The extracted text is the immutable
requirements source; uploaded sources additionally retain safe original
filename, normalized content type, and SHA-256 provenance without retaining the
raw file. AI failure leaves one usable manual draft and opens the same review
surface for manual completion. The routine UI exposes one AI create action and
one final save action; the final transaction confirms the exact reviewed
requirements, opens the draft vacancy atomically, and redirects to
vacancy-scoped CV intake. Legacy draft-edit services remain available for
history/correction support but are not a second routine creation path.

### matching

Hard filters, shortlist construction, AI assessments, evidence, scores, and recruiter decisions.

### outreach

Editable email drafts, exact-version approval, and audited email-app/copy/export
handoff history.

### operations

Durable application-owned batch jobs, isolated targets, leases, idempotency,
explicit retry, and tenant-scoped operational status. The worker calls existing
candidate and matching services; it does not bypass their authorization,
evidence, freshness, or human-review rules.

### evaluation

Version-controlled synthetic fixture schemas, candidate/vacancy data, frozen
expected deterministic ranks, and complete relevance judgments for release
evaluation. This is a plain support package, not a Django app or production data
model. Its loader uses existing candidate, private-document, profile,
requirements, and shortlist services inside one isolated organization; it makes
no provider request and rolls back database and generated-file writes when a
frozen expectation does not reproduce.

The read-only EVAL-002 measurement service binds that manifest to the exact
isolated organization through synthetic source references and vacancy titles,
then rejects incomplete candidate/vacancy sets or stale deterministic runs. It
computes nDCG@5, precision@5, and expected-top overlap independently for the
deterministic shortlist ordering and for a complete current assessment-score
ordering. Deterministic rank is only a stable tie-break for equal AI scores; no
deterministic and AI score is blended. Missing or profile-stale assessment
coverage is reported unavailable, and the report exposes only dataset identity,
vacancy codes, aggregate metrics, and counts. It creates no persistence,
provider request, usage event, decision, or outreach action.

The read-only EVAL-003 explanation-review service uses the same exact workspace
binding and audits only each shortlist entry's latest assessment tied to its
current confirmed profile and requirements. It reconstructs application-owned
requirement/evidence references, verifies the stored snapshots and full
requirement coverage, and flags explicit protected-attribute terminology,
unsupported measured or quoted claims, and match citations with no direct
lexical support. Partial coverage remains unavailable rather than being treated
as clean. Reports expose only synthetic vacancy/candidate codes, versions,
locations, issue codes, and counts; they copy no evidence or provider text and
make no provider request or domain write. The same high-confidence protected-
attribute detector rejects new assessment output before persistence, while
lower-confidence support findings remain review signals rather than automatic
candidate decisions.

### ai_gateway

Application-level interfaces around Python AI Toolkit. No views or models call the toolkit directly.

`ai_gateway` is a plain application boundary rather than a model-owning Django
app. Business services depend on its `AIGateway` protocol and application-owned
`AIGatewayResult`; they do not import toolkit clients, results, or exceptions.
The initial protocol exposes one validated structured-request primitive. The
vacancy, candidate, assessment, and outreach services added in later roadmap
tasks will own their domain schemas and prompts and receive this gateway through
an explicit dependency or the configured gateway factory.

`ToolkitAIGateway` uses only the published v1.0.0 Django integration to construct
`AIClient`, then calls its structured `ask()` method. Construction is lazy: a
missing API key cannot break startup, checks, migrations, deterministic matching,
or ordinary tests. One gateway instance reuses one client, while the application
factory does not keep global mutable state and can be replaced by a test factory.

The gateway result contains only validated Pydantic data plus request ID, model,
duration, retries, token counts, and estimated cost when the toolkit supplies
them. Raw and original model responses are not exposed. Toolkit configuration,
provider, parse, and schema failures become bounded application error classes;
underlying messages and exception chains are suppressed from normal application
error handling. `AIUsageEvent` persists the safe result metadata or a bounded
failure category without expanding the gateway contract.

Toolkit file logging is disabled in application settings. The application does
not log prompts, CV text, contact data, raw responses, or translated exception
details.

`FakeAIGateway` is the reusable provider-free business-service test double. It
implements the same runtime-checkable application protocol, shares prompt/type
input validation with `ToolkitAIGateway`, captures normalized calls, returns a
configured static or dynamic Pydantic response plus deterministic safe metadata,
or raises a configured bounded error. A mismatched fake response is a test
programming error rather than a simulated provider result.

### audit

Safe AI usage events plus privacy-relevant access and deletion events. Audit
storage contains no prompts, raw model responses, source descriptions, CV text,
candidate identity/contact data, recruiter notes, outreach content, provider
exception messages, or user-visible validation messages.

`AIUsageEvent` belongs directly to an organization and optionally retains the
actor. It uses controlled workflow/object-type values plus numeric target/result
IDs instead of domain foreign keys, allowing non-identifying operational history
to survive actor or candidate deletion without retaining copied candidate data.
Organization deletion is protected while usage history exists; actor deletion
sets the attribution to null.

An authorized business service creates a pending event only after its local
preconditions pass and immediately before configured gateway construction. A
successful event is finalized in the same transaction as the requirements
update, profile draft, or assessment and stores request ID, model, duration,
retries, optional token counts/cost, schema version, and completion time. Gateway
failures store only one allow-listed code and stage. When a response completes but
application evidence/concurrency validation rejects it, the event may retain the
safe response metadata with a generic application-validation code. Provider
failures expose no result metadata through toolkit v1.0.0, so those fields remain
blank rather than being inferred.

Completed usage events are immutable and database constraints keep status,
completion, result, and failure fields consistent. An unexpected process or
programming interruption may leave a pending event for later operational
diagnosis; the application does not hide unrelated programming exceptions.
Django admin exposes the ledger read-only. `AuditEvent` is a second immutable,
organization-owned ledger with controlled action/object values, a numeric object
ID, optional actor, schema version, and timestamp only. It records staged
candidate deletion, retention flags, cancellation, completed purge, private CV
download, and vacancy deletion. Model and queryset writes reject mutation or
deletion, organization deletion is protected, and actor deletion nulls attribution.

The tenant-scoped privacy dashboard combines this minimized ledger with compact
views over existing immutable AI usage, CSV-source, assessment, decision,
outreach-approval, and copy/export records. It intentionally omits all copied
domain content. Candidate/source/document retention exceptions and deleted-
candidate minimization findings are calculated from organization-scoped records.
Operational recovery is implemented in `PROD-003`. Aggregate AI usage reporting
is implemented in `PROD-004`; production deployment and monitoring guidance
remains `PROD-005`.

`CR-002` adds a separate content-free `DataLifecycleEvent` ledger because an
organization purge must remove the organization foreign-key graph while still
retaining the policy action's organization/object IDs, actor-or-system marker,
policy version, and time. It never copies domain content. An immutable
`OrganizationTombstone` retains only the former numeric organization ID, policy
version, request time, and purge time.

`CR-001` adds an immutable `TenantManagementEvent` ledger for organization
creation and membership create/activate/deactivate actions. It stores only the
organization ID snapshot, optional subject-user ID snapshot, controlled role,
actor, action, schema version, and time. It has no organization foreign key, so
the content-free evidence can survive a later tenant purge without retaining an
organization name, username, email, password, or recruitment content.

### Dependency-aware data lifecycle

- Each organization has a versioned retention policy with conservative defaults:
  7 days for abandoned pending intake, 90 days for completed job history, 180
  days for uncommitted workflow history, 365 days for minimized metadata, and a
  30-day organization recovery window.
- A legal hold blocks all scheduled lifecycle deletion. Active tenant-scoped
  exceptions can block a whole retention group or one generic object ID.
- The administrator dashboard is a dry-run first: it shows only aggregate bundle
  counts, blocked counts, and estimated temporary private bytes. Applying it
  requires an exact confirmation phrase and recalculates eligibility inside a
  transaction.
- Expired pending intake is marked discarded only after its private file and
  extracted/proposed payload are removed. Completed jobs are deleted with their
  task rows. No AI/domain result is deleted through the job-history cleanup.
- An obsolete match run is eligible only if it is older than policy, is not the
  latest run for its vacancy, and has no recruiter decision or outreach. An
  abandoned outreach chain is eligible only when its newest version is older
  than policy and no version was finally approved, copied, or exported. The
  complete chain is removed; a middle parent is never selected alone.
- Candidate/source/document dates retain the existing staged individual review
  and candidate dependency purge. CR-002 does not silently convert those dates
  into automatic candidate decisions.
- `RET-001` will build on that staged workflow rather than replace it: inactive
  reusable candidates default to 24 months from a defined meaningful activity,
  organizations may choose 12 months, administrators receive 30 days' warning,
  and passive reads or AI/background jobs do not reset the clock. Exact event
  calculation and migration remain subject to task-level approval.
- Organization deletion first sets the organization inactive and records its
  recovery deadline. A still-active organization administrator membership can
  recover it before that deadline through a dedicated route. After the deadline,
  the scheduled service verifies private-file deletion, removes the full tenant
  dependency graph, and retains only the content-free lifecycle evidence.

### AI usage reporting

The organization **AI usage** page is a read-only derived query over
`AIUsageEvent`; it introduces no mutable summary table or copied reporting
record. Authorized recruiters can filter by a bounded period or controlled
workflow and inspect aggregate attempts, outcomes, success rate, available
tokens/cost/latency/retries, stale pending attempts, workflow/model breakdowns,
safe failure categories, and at most 90 displayed daily rows.

Each aggregate retains an availability count. Missing provider metadata is
reported as unavailable rather than coerced to zero or estimated. Retry metadata
is considered available only when a provider response supplied request metadata,
because the persisted numeric default cannot prove what happened for a gateway
failure. The page exposes neither per-request IDs nor prompt, response, source,
CV, candidate/contact, recruiter-note, decision, or outreach content. Existing
indexes and fields support the query, so `PROD-004` adds no persistence or
migration.

## Identity and organization policy

- `accounts.User` is the swappable Django user model. It keeps Django's standard
  username-based authentication during the foundation sprint.
- `accounts.User.is_platform_owner` is an explicit managed-SaaS capability. It
  allows organization provisioning, administrator-membership management, and
  staged tenant lifecycle actions but never bypasses organization querysets or
  object authorization.
- `organizations.Organization` is the ownership and data-isolation boundary.
- `accounts.OrganizationMembership` links a user to an organization as either an
  `admin` or `recruiter` and can be deactivated without deleting its history.
- An organization `admin` role does not grant Django `is_staff` or `is_superuser`
  status. It includes ordinary recruiter capabilities within that organization
  plus organization settings access. Django administration access is managed
  separately.
- A user may belong to several organizations. The dashboard presents an explicit
  workspace choice and shared navigation exposes a switch action only when more
  than one active membership exists.
- Organization-aware query helpers and object authorization are introduced in
  `FOUND-003`; views must use them rather than infer access from a role name.
- `organizations.ClientCompany` belongs to exactly one organization. Creating no
  client companies is the supported direct-employer mode; agency vacancies may
  reference one later, but that relationship will remain optional.
- Organization administrators create and edit client reference metadata and
  explicitly deactivate/reactivate records through **Organization settings**.
  Stable slugs are generated by the application and are not exposed as required
  recruiter input. Client records create no tenant, membership, candidate
  ownership, or login account.
- Active same-organization clients are available to recruiters on vacancy forms.
  Deactivation removes a client from new assignments without changing any
  existing vacancy foreign key; only a vacancy already linked to that inactive
  client may retain it while other vacancy details are edited.
- Active user, organization, and membership state are all required for
  organization-scoped application access. Django staff or superuser status does
  not bypass this rule outside the separate Django admin surface.
- Platform owners create a tenant and first administrator atomically. They may
  add, deactivate, or reactivate administrator memberships, but at least one
  active administrator must remain. Organization administrators create/link and
  activate/deactivate recruiter memberships only. Existing accounts are linked
  without changing their password or global active state; membership removal
  affects only one workspace. Authenticated users can replace temporary passwords
  through Django's session-preserving password-change workflow.
- Organization-owned querysets expose `for_organization()` for an explicit
  tenant boundary and `visible_to()` for membership-filtered application reads.
- Authorization helpers provide ordinary-member, organization-administrator,
  and organization-owned-object checks. Service and view boundaries must still
  call the appropriate helper even after filtering a queryset.

## Foundation user interface

- The MVP uses server-rendered Django templates and a small project-owned CSS
  layer without a JavaScript framework.
- Authentication uses Django's built-in login and logout views. Logout is a
  CSRF-protected POST action rather than a state-changing link.
- Every response that began with an authenticated user and returns HTML carries
  `Cache-Control: no-store, private, max-age=0`, `Pragma: no-cache`, and
  `Expires: 0`. This prevents tenant and platform pages from being restored from
  browser history after logout. Anonymous HTML and non-HTML responses, including
  public static assets, retain their existing cache behavior.
- The dashboard entry point redirects users with one active membership directly
  to that organization and asks users with several memberships to select one.
- A platform owner with no tenant membership is routed to the separate platform
  organization list rather than a tenant dashboard. Platform pages use only
  organization/membership metadata and never pass a tenant context into shared
  candidate navigation.
- Before real client onboarding, `ACCESS-001` must reject creation or activation
  of an organization membership whose subject account is a platform owner.
  Platform owners should use a separate internal/demo organization and non-
  platform test account for routine testing. Django superuser/infrastructure
  access remains an exceptional documented support boundary, not tenant
  membership.
- Users without an active membership receive a safe access message that does
  not disclose organization names.
- Organization dashboard URLs resolve through `Organization.objects.visible_to()`;
  inaccessible or inactive organizations return `404` to avoid disclosing their
  existence.
- Navigation exposes Django administration only to Django staff. Organization
  administrator membership alone does not grant Django admin access.
- The organization dashboard leads with direct **Add candidates** and **Create
  vacancy** actions for both administrators and recruiters. Its role badge is the
  single role indicator; count cards link to the corresponding workspace, with
  client management available only to administrators.
- Administrator-only team, client, and organization settings are presented as
  optional setup that never blocks recruitment work. The dashboard does not use
  a mandatory onboarding wizard or imply that administrators need a duplicate
  recruiter account.

## Core data model

- `Organization`
- `OrganizationMembership`
- `ClientCompany`
- `Candidate`
- `CandidateIntakeBatch`
- `CandidateIntakeItem`
- `CandidateDocument`
- `CandidateProfile`
- `Vacancy`
- `VacancyRequirements`
- `MatchRun`
- `MatchAssessment`
- `ReviewDecision`
- `OutreachDraft`
- `OutreachDraftApproval`
- `OutreachDraftAction`
- `AIUsageEvent`
- `AuditEvent`
- `DataLifecycleEvent`
- `TenantManagementEvent`

### Candidate intake records

- `CandidateIntakeBatch` belongs to one organization and records the source,
  lawful-basis assertion, consent/contact-permission state, permission notes,
  and candidate/source/document retention defaults once for a reviewed group of
  CVs. It is open, completed, or discarded and retains actor/time attribution.
- `CandidateIntakeItem` temporarily holds one validated private PDF/DOCX plus
  local identity proposals and controlled review flags. Its opaque private path
  is separate from accepted candidate-document paths. Pending items contain the
  minimum bytes/text needed for review; created or discarded items are forced to
  clear the temporary file, extracted text, identity proposals, hash, and file
  metadata while retaining only minimized processing status, an optional
  candidate link, and an exact nullable link to the accepted private document.
  The document link enables later batch profile review without retaining or
  guessing from staging filenames or identity data.
- `Candidate` belongs to exactly one organization and holds only the minimum
  identity/contact fields needed before structured profile extraction.
- Candidate lifecycle metadata distinguishes active, inactive, deletion-requested,
  and deleted records. Deletion states require their relevant audit timestamp.
- `CandidateSource` belongs to a candidate and records source type/name/reference,
  obtained date, stated lawful basis, consent status, contact permission, notes,
  retention date, and the user who recorded it. These fields document the
  organization's assertion; they do not certify legal compliance.
- `CandidateDocument` belongs to a candidate and records document type, original
  filename, opaque storage key, content type, byte size, SHA-256 hash, retention
  date, uploader, and deletion timestamp.
- Candidate, source, and document querysets all require explicit organization
  scoping or an active user/membership path. Related objects expose their owning
  organization for the shared object-permission helpers.
- Stored document paths retain only the extension from the supplied filename and
  use an opaque UUID. No public media URL exists.
- PDF and DOCX CV uploads are validated and synchronously extracted before their
  metadata is committed. The service enforces a 10 MB file limit plus bounded
  page, archive-entry, expanded-byte, compression-ratio, and extracted-text limits.
- Successful extraction stores normalized content type, size, SHA-256, text,
  status, timestamp, retention date, and uploader. Failed validation or extraction
  stores neither a document row nor file bytes and returns a bounded public error.
- SHA-256 duplicate checks are organization-local and advisory. The same bytes in
  another organization neither disclose nor block that organization's upload.
  The final same-organization check and save are serialized with database row
  locks so concurrent uploads do not create an avoidable duplicate race.
- Recruiter HTML shows safe document metadata only and exposes neither storage
  paths nor extracted CV text. An authenticated tenant-scoped route downloads
  the original as an attachment only after the application repeats service-layer
  authorization and verifies its stored length and SHA-256. Responses are
  private/no-store, use the validated content type and safe original basename,
  and include browser hardening headers; failures never reveal the storage key.
- Upload validation rejects Unicode control/format filename spoofing, executable
  or embedded PDF features, duplicate or symlink DOCX entries, embedded active
  Word content, and unsafe external package relationships while retaining normal
  PDF and DOCX hyperlinks. Existing size, page, expansion, compression, XML,
  encryption, signature, and extracted-text limits remain enforced.
- Organization-row and candidate-row locks serialize the final same-organization
  hash check and save, closing the duplicate-upload race while keeping equal
  document bytes isolated and permitted across organizations.
- Textless/scanned PDFs are rejected rather than silently stored as usable CV
  text. OCR is a separately approved future capability.
- Retention/deletion services must remove underlying stored bytes; deleting a
  Django database row alone does not guarantee storage deletion.
- Candidate deletion is staged. An organization member first creates an
  inspectable request that freezes uploads, extraction, matching, and other new
  processing while retaining the data for review. An organization administrator
  can cancel and restore the exact prior active/inactive status, or approve a
  second irreversible purge action. Candidate-level retention expiry can be
  reported or scheduled to create the same staged request, but never purges data
  automatically; source and document expiry remain individual review signals.
- Administrator-approved candidate purge removes candidate contact fields,
  provenance rows, document database rows, stored document bytes, and extracted
  text. Document deletion cascades its candidate-profile versions and any
  AI-published skill evidence. It retains only the candidate primary key,
  organization ownership,
  creator attribution, a non-identifying placeholder name, and deletion
  timestamps as a minimal tombstone. Deleted candidates are excluded from
  recruiter lists, detail routes, and uploads.

### Candidate intake workflow

- Recruiter-facing candidate routes resolve the organization through active
  membership and return `404` for inaccessible organizations. Intake services
  repeat the membership check so non-view callers cannot cross the tenant boundary.
- Manual entry creates the candidate and its source/provenance row in one database
  transaction and may validate and attach one private CV in that same action.
  A failed CV rolls the candidate/source write back. Only the full name and the
  prefilled source label are required; consent, lawful-basis, and contact-
  permission values default to explicit unknown/not-recorded states rather than
  inferred permission.
- Recruiter forms translate the stable internal source fields into **Reason for
  storing data**, **Consent**, **Allowed contact**, and **Delete or review on**.
  Consent defaults to Not recorded and allowed contact defaults to Not confirmed;
  neither AI nor the interface silently grants permission. Candidate detail and
  outreach review use the same plain-language translations.
- Reviewed bulk intake creates one tenant-scoped batch before any candidate.
  Shared source, lawful-basis, consent, contact-permission, notes, and retention
  defaults are recruiter assertions and are never inferred by AI.
- Each upload request accepts at most ten files and 10 MB combined, and a batch
  accepts at most fifty items. Existing per-file 10 MB PDF/DOCX signature,
  active-content, archive, resource, and text-extraction limits run independently;
  one rejected file stores no row or bytes and does not roll back valid files.
- Candidate name, email, phone, and header location are proposed only by bounded
  local parsing. Missing, multiple, or filename-derived values receive explicit
  review flags. Contact data and identity are not sent to the provider, and the
  recruiter can edit every proposed field before selecting a row.
- Exact document hashes and stable email/phone/source-reference identity checks
  are organization-local. Exact-file duplicates are rejected before intake
  persistence; possible identity duplicates remain pending with an authorized
  link and cannot create a second candidate silently.
- Selected rows create the candidate, `DOCUMENT_UPLOAD` provenance, and accepted
  private `CandidateDocument` in one database transaction after the staged file
  is revalidated and integrity-checked. One row's validation or duplicate error
  does not block other selected rows. Candidate/source/document retention values
  come from the batch.
- An optional UTF-8 candidate mapping CSV can populate pending review fields in
  the same workflow. It requires `cv_filename` and `full_name`, permits bounded
  contact/location/source-reference fields, and joins only when exactly one
  pending item has the exact filename. Missing, repeated, or conflicting names
  remain unresolved; neither candidate name nor fuzzy similarity is used.
- Successful or explicitly discarded rows clear their temporary file, extracted
  CV text, identity/contact proposals, and file metadata. Discarding an open
  batch performs the same minimization for every remaining pending item without
  changing candidates already created.
- An explicit checked action queues only the newly accepted CV IDs through the
  existing durable candidate-profile workflow. Queueing makes no provider call
  in the web request and creates no profile confirmation, candidate decision, or
  outreach action. The worker continues to create evidence-validated drafts only.
- A separate intake profile-review action resolves drafts only through each
  created item's exact accepted-document link. It includes a draft only after
  ordinary evidence validation and when there is no profile ambiguity,
  sensitive-content flag, changed source, inactive/deleting candidate, missing
  link, or newer-confirmed-profile exception. The recruiter sees included and
  excluded counts and can open every available profile before one explicit POST
  confirms all eligible rows. The existing per-profile confirmation transaction
  creates each actor/timestamp record and grounded matching facts; exception
  drafts remain unchanged, and no assessment, candidate decision, outreach, or
  send action is created.
- CSV import accepts UTF-8 comma-separated data with a required `full_name` column
  and optional `email`, `phone`, `location`, `source_reference`, and
  `retention_until` columns. A project-provided header template and on-page format
  guidance let a recruiter prepare the file without developer help.
- File-level structure, encoding, size, and row limits are checked before any row
  is created. Valid rows can still be created when other data rows fail field
  validation, and the authorized recruiter receives an in-memory per-row report.
- A completed import targets the report section on the returned page so the
  browser brings the created/duplicate/invalid summary into view without a
  client-side application or persistent import record.
- Duplicate detection is limited to the current organization. It uses
  case-insensitive email, normalized phone digits, and exact stable source
  references. Names alone are never treated as identity, existing rows are never
  overwritten or merged, and deleted/inactive records still prevent accidental
  silent recreation when a stable identity matches.
- Duplicate reporting is an intake safety aid rather than a universal identity
  guarantee. Concurrency hardening and durable import/audit events remain part of
  the later production workflow.

### Candidate profile extraction and confirmation

- `CandidateProfile` is a numbered, organization-scoped snapshot tied to one
  successfully extracted CV and its SHA-256/text SHA-256 source identity. It
  records bounded structured employment, skill, location, work-mode, language,
  education, certification, employment-type, and availability facts; exact
  source evidence; explicit ambiguities; and whether sensitive prefixed content
  was removed before the request.
- Extraction is a recruiter-triggered POST action. The service repeats tenant,
  candidate, document, lifecycle, document-type, extraction-status, and source-
  size checks. It redacts the candidate name, email addresses, phone numbers,
  URLs, contact-labelled lines, and protected/sensitive prefixed lines before
  constructing an untrusted-document prompt.
- The application-owned schema forbids extra fields, bounds all values, requires
  evidence for every returned fact, and requires either grounded facts or an
  explicit ambiguity. A second application check normalizes whitespace and
  verifies that every evidence excerpt occurs in the redacted source.
- The prompt requires a whole-source skill scan, including profile summaries and
  employment narrative rather than only headings named Skills or Technologies.
  It requests every distinctly and explicitly named job-relevant technology,
  tool, method, or competency using source-supported wording. Related explicit
  facts remain separate, while synonyms, umbrella skills, and tool-to-method
  implications are not inferred.
- If a schema-valid response fails only this application-owned grounding check,
  the service records that request as an application-validation failure and makes
  exactly one correction request against the same redacted source. The correction
  prompt contains privacy-safe field locations but not the failed output, requires
  a complete replacement with contiguous verbatim excerpts, and cannot relax the
  deterministic validator. The corrected request has its own safe usage event.
- A corrected response is saved only if every excerpt and fact-to-excerpt link
  passes. A second grounding failure names only bounded schema areas, makes no
  further request, and saves no profile or candidate skill.
- Successful extraction creates only a new draft version. It stores validated
  structured output but never stores prompts, raw provider responses, or contact
  values. Provider, schema, authorization, stale-source, deletion, and size
  failures create no profile and expose only bounded recruiter-facing errors.
- Confirmation is a separate POST action. A confirmed snapshot is immutable and
  becomes the candidate's current matching profile; a newer draft never replaces
  it, and an older draft cannot supersede a newer confirmed version.
- Before individual or intake-batch confirmation, one deterministic review
  compares overlapping trusted facts. A non-blank candidate location that differs
  from the CV-profile location is a blocking conflict. Both paths use the same
  function, so the batch action cannot bypass the individual guard.
- Recruiter correction creates a separate numbered draft against the same
  unchanged source document and hashes. It can correct supported summary,
  location, work-mode, availability, and ambiguity values and remove a
  misclassified existing skill. It cannot add unsupported skills; the complete
  replacement must pass the same schema and verbatim evidence validation as AI
  extraction. Existing and confirmed versions remain unchanged.
- Confirmation publishes profile skills as inspectable `CandidateSkill` rows
  linked to both the source document and source profile. Recruiter/manual skill
  assertions are preserved; confirming a replacement profile removes only the
  earlier AI-published assertions from the same source document.
- Deterministic filtering consumes only confirmed profile facts and evidence.
  Explicit matching facts can pass a rule, while absent or non-matching profile
  facts remain unknown and eligible for recruiter review. A confirmed profile
  changes the candidate matching signature and makes affected historical runs
  stale; a draft profile does neither.

Candidate identity/contact and candidate-source operational assertions have
tenant-scoped correction routes. Services lock the authoritative row, refuse
edits during deletion, repeat organization access checks, and recheck tenant-local
duplicate identifiers or source references. Each successful change records only
a minimized immutable audit action/object ID; private values and before/after
content are not copied into the audit ledger.

### Vacancy intake records

- `Vacancy` belongs to exactly one organization and may reference an optional
  client company for agency use. The model rejects client companies owned by a
  different organization; direct-employer vacancies leave the field empty.
- A client-company deletion does not delete a vacancy. It clears the optional
  relationship so the vacancy and its requirement history remain available.
- Vacancy lifecycle state is limited to draft, open, paused, or closed. Vacancy
  description text remains application-owned input and is not sent to an AI
  provider by the model layer.
- `VacancyRequirements` rows are numbered snapshots unique within a vacancy.
  Each records its schema version, creation method, source-description snapshot,
  structured requirements, recruiter-visible ambiguities, author, and creation
  time so later matching results can identify the exact input version.
- Requirements are editable while draft. Confirmation requires a recruiter actor
  and timestamp; a confirmed snapshot is immutable and corrections create a new
  version. The latest confirmed version is the vacancy's current requirements;
  a newer unconfirmed draft does not silently replace it.
- Requirement list fields validate as lists of non-blank strings. Their original
  wording remains part of the immutable snapshot while matching-owned normalized
  skill links and typed constraint rules provide deterministic identities.
- Vacancy and requirement querysets provide explicit organization scoping and
  active-membership visibility. Requirement rows expose their vacancy's
  organization for the shared object-permission helpers.
- Recruiter-facing vacancy routes let active organization members list vacancies,
  create a direct-employer or same-organization-client vacancy from pasted text,
  and immediately review the first manual requirements draft. Authorization is
  repeated at both view and service boundaries.
- Recruiters may edit a vacancy's display title and optional client relationship
  without altering its original description or any versioned requirements source
  snapshot. New assignments require an active same-organization client. The
  current inactive client can be retained on its existing vacancy only.
- Administrator vacancy forms provide a same-origin return-and-select shortcut
  into the client-company settings creation action. Recruiters can select
  existing active clients but cannot administer client records.
- Requirements list fields use recruiter-friendly one-item-per-line inputs that
  trim blanks and case-insensitive duplicates before persisting validated JSON
  lists. Unknown values remain explicitly blank or `unknown` rather than inferred.
- A recruiter can save a draft repeatedly and explicitly confirm it only after at
  least one meaningful structured requirement is recorded. Confirmation is a
  POST-only action that records the actor and timestamp.
- Confirmed requirements remain immutable. A correction action copies the current
  confirmed snapshot into the next numbered manual draft; if a draft already
  exists, the app reopens it instead of silently creating parallel drafts.
- Recruiters manage vacancy lifecycle from the vacancy detail page through
  POST-only transitions: draft to open, open to paused or closed, paused to open
  or closed, and closed to open. Opening always requires a confirmed requirements
  version. The service repeats tenant authorization, validates the transition,
  and serializes concurrent updates before changing the status.
- Recruiters can delete a vacancy through a separate confirmation page. This is
  a soft deletion: the vacancy is closed and excluded from recruiter lists and
  normal object routes, while its description, immutable requirements history,
  deletion actor, and deletion timestamp remain available for future match
  integrity and administrative audit. Service calls reject later lifecycle or
  requirements mutations on a deleted vacancy.
- The vacancy title and each requirement version's preserved source-description
  snapshot are the application input used by AI-assisted extraction through the
  application gateway.
- A recruiter can trigger AI extraction only for an editable requirements draft.
  The business service repeats organization authorization and rejects confirmed
  versions, deleted vacancies, blank sources, and sources over 30,000 characters
  before constructing a gateway request.
- The application-owned `vacancy_requirements_extraction.v2` Pydantic schema
  forbids extra output, bounds every field, accepts only controlled work-mode and
  employment-type values, and rejects duplicate or cross-group skill entries.
  Missing facts stay empty, null, or `unknown`; they are not inferred.
- The source text is explicitly treated as untrusted data in the prompt. Output
  instructions exclude protected and sensitive criteria and produce only a
  generic recruiter/legal-review ambiguity when such source content is detected.
- Before persistence, application-owned normalization also prevents general
  requirements from becoming skills merely because they appear under a
  Requirements heading. Recognized language phrases move to language
  requirements; availability, attendance, scheduling, motivation, commitment,
  willingness, and work-eligibility phrases remain notes-only hard constraints.
  Classification checks the complete supporting source sentence, so a provider
  cannot turn a fragment such as `Consulting profession` from a motivation
  statement into a skill by shortening its label.
  This produces the same categories when equivalent pasted and uploaded source
  text receives different provider classifications.
- Section-aware validation excludes curriculum/learning topics from both skill
  lists and excludes credentials awarded by a programme from applicant
  certification requirements. Education entries are reconstructed from the
  source's applicant/mandatory statements, avoiding provider-dependent splitting.
- Each successful draft stores a policy version, a normalized canonical-source
  fingerprint, and the normalized extraction snapshot. When the source includes
  an explicit `Title:`, `Job title:`, `Position:`, or `Role:` line, that title is
  canonical and the temporary form title is not prepended. A later identical
  input may reuse that snapshot only inside the same organization. This avoids a
  second provider call and makes summaries, ambiguities, and structured fields
  stable across pasted/uploaded representations without crossing tenant or
  retention boundaries. Policy changes use a new version and cannot reuse an
  older snapshot.
- Policy v4 also removes non-actionable programme-role/seniority ambiguities and
  an unstated-minimum-years warning when the source explicitly says prior
  experience is not required. A provider-proposed must-have that resolves to a
  language or general requirement cannot leave a duplicate skill ambiguity.
- A successful response updates the same requirements draft, marks its creation
  method AI-assisted, resynchronizes normalized skills, and remains subject to
  ordinary recruiter editing and explicit confirmation. It does not alter the
  preserved source snapshot or create a confirmed matching input.
- AI-suggested hard constraints are stored only in the existing non-executable
  notes list. A recruiter must deliberately create typed rules through the normal
  editor before deterministic filtering can use them.
- The service snapshots the draft and typed-rule state before the request and
  rechecks it under a database lock before applying the response. A concurrent
  edit therefore prevents stale AI output from overwriting newer recruiter work.
- Safe request metadata and bounded failure categories are persisted separately
  as `AIUsageEvent` records. Ordinary tests substitute a fake gateway and make no
  provider request.

Structured AI outputs are stored with a schema version and the relevant source
versions so their evidence boundary remains inspectable when inputs later change.

### Deterministic matching definitions

- `matching.Skill` is an organization-owned canonical identity. Its stored key
  uses Unicode NFKC, collapsed whitespace, and case folding while preserving
  punctuation. An application-owned, versioned matching policy adds only a
  small controlled alias set for unambiguous role/activity wording such as
  `Python development` and `Professional Python development experience` to
  `Python`. Unknown terms remain distinct, and
  unrestricted substring matching is forbidden, so `Java` and `JavaScript`
  cannot match.
- `RequirementSkill` links a skill to one vacancy-requirements version as either
  must-have or nice-to-have, retaining the recruiter/source label and list order.
  The same canonical skill cannot appear twice in one version; must-have wins if
  duplicate raw values occur across both legacy list fields.
- Saving through the recruiter requirements service synchronizes canonical
  skill links while `RequirementSkill.source_label` retains the original
  recruiter/provider wording. Confirmation rechecks them, and the initial
  matching migration backfills existing versions without changing original
  recruiter input. Filtering and scoring canonicalize both sides again at
  runtime so confirmed records created before a controlled alias was introduced
  benefit without data rewriting or re-extraction.
- `CandidateSkill` records a candidate skill assertion with its source label,
  optional years, evidence, and optional source document. Evidence remains
  inspectable application data and is removed when the candidate is deleted.
- `HardConstraintRule` belongs to exactly one requirements snapshot. Supported
  types are required skill, minimum years of experience, location, work mode,
  language, education, certification, and employment type. Each type has one
  explicit operator and one validated payload shape; arbitrary free-text notes
  are not silently promoted into executable rules.
- A required-skill rule must reference a normalized must-have skill in the same
  requirements version. Work-mode and employment-type rules use the existing
  controlled vocabularies. Numeric thresholds cannot be negative.
- Missing candidate information has one enforced result: keep the candidate for
  recruiter review as unknown. No rule type represents a protected or sensitive
  personal characteristic, and rules do not make hiring decisions.
- All matching-definition querysets support explicit organization scoping and
  active-membership visibility. Creation services repeat authorization checks,
  and cross-organization candidate, document, skill, and requirement links fail
  model validation.
- Normalized links and typed rules are editable only while their requirements
  version is a draft. They become immutable with confirmation and are copied,
  rather than changed, when a recruiter creates a correction version.
- The normal draft requirements screen lists typed rules and links to guided add
  and edit forms plus a separate delete-confirmation screen. Rule type determines
  the operator and payload shape; the UI never exposes configurable operators or
  an alternative missing-fact outcome. Required-skill choices come only from the
  draft's saved normalized must-have skills.
- Draft saves resynchronize normalized skills and then revalidate every typed
  rule in the same transaction. Confirmation repeats that validation, so removing
  a skill referenced by an executable rule cannot create a silently inconsistent
  confirmed snapshot. Confirmed rules are visible on the vacancy detail page but
  have no mutation actions.
- Deterministic evaluation uses only the current confirmed requirements version
  and active candidates explicitly associated with the vacancy in the same
  authorized organization. Draft,
  deleted-vacancy, inactive-candidate, and cross-organization inputs are rejected.
- Every typed rule produces an inspectable result containing its recruiter source
  wording, expected value, observed candidate fact, available evidence,
  explanation, and `pass`, `fail`, or `unknown` outcome. Any failure makes the
  candidate ineligible at this stage; no failures plus an unknown keeps the
  candidate for review; all passes produce a passed result.
- A recorded normalized candidate skill proves a required-skill pass. Absence of
  a skill assertion stays unknown. Recorded skill-years can prove that a minimum
  duration is met, but lower partial evidence cannot prove total experience is
  insufficient. An explicit candidate location is compared using the rule's
  conservative normalized equality and can pass or fail.
- Work mode, language, education, certification, and employment type remain
  unknown until a structured candidate profile supplies those facts. Evaluation
  never keyword-searches raw CV text or infers facts from missing records.
- Recruiters open a vacancy's **Evaluate candidates** page to inspect summary
  counts and per-candidate rule tables. Results are computed on request for the
  identified confirmed version and are not a ranking or hiring decision.
- A shortlist generation request repeats tenant authorization and accepts only
  the vacancy's current confirmed requirements. It runs the hard-filter stage
  first and excludes every candidate with an explicit failure. Passed and
  needs-review candidates remain eligible for scoring.
- Relevance scoring uses only canonical requirement-skill links and recorded
  candidate-skill assertions. Algorithm v3 preserves the v2 two-to-one
  must-have/nice-to-have weighting and deterministic largest-remainder
  apportionment, while comparing controlled canonical identities and counting
  at most one weighted row per canonical requirement. Cent-level rounding is
  stable by requirement order. Missing skill evidence earns zero points but is
  never converted into a hard-filter failure.
- Ranking sorts by score descending, uses passed-before-review only as an equal-
  score tie-break, and finally uses the stable candidate record ID. Candidate
  names, contact data, raw CV text, and protected characteristics do not affect
  the order.
- `MatchRun` persists the confirmed requirements version, scoring algorithm
  version, recruiter actor, generation time, fixed limit of 20, and evaluated and
  eligible counts. Each `ShortlistEntry` persists rank, score, hard-filter
  outcome, group match counts, and a JSON score breakdown containing only the
  relevant skill wording, evidence, match state, and points.
- Candidate deletion removes that candidate's shortlist entries and their
  evidence snapshots. The non-identifying run-level version, algorithm, limit,
  and aggregate counts remain, including the number originally shortlisted.
- Recruiters generate a run through a POST-only action and can inspect the latest
  or earlier version-labelled report. Generating again creates history rather
  than overwriting a previous run. Explicit failures never enter the shortlist,
  regardless of their possible skill score.
- Every generated run stores a versioned SHA-256 signature of its immutable
  requirements inputs and another signature of the active vacancy candidate-set facts
  used by filtering, scoring, and evidence display. The signatures retain no raw
  candidate payload and cannot be used as replacement profile data.
- Staleness is evaluated against current authorized inputs when a run is viewed.
  A newer confirmed requirements version, a matching-definition change, an active
  associated-candidate addition/removal, or a change to candidate location, skill,
  experience, evidence, or evidence-document reference marks the historical run
  stale. Contact, source, retention, and other facts unused by deterministic
  matching do not create false invalidation.
- Runs created before versioned input signatures are explicitly stale rather
  than assumed current. Stale history remains inspectable and is never silently
  recomputed; recruiter-triggered regeneration creates a separate current run.
  AI assessment and recruiter decisions remain later, separate stages.
- A run whose scoring algorithm version differs from the current application
  policy is also stale. Its saved ranking and breakdown remain immutable, while
  regeneration creates a new run under the current algorithm.

### Evidence-based AI match assessment

- `MatchAssessment` is an immutable numbered snapshot for one `ShortlistEntry`.
  It also references the exact confirmed `VacancyRequirements` and confirmed
  `CandidateProfile` used, stores schema version `match_assessment.v1`, and is
  removed with the candidate's shortlist entry/profile when candidate data is
  deleted.
- Assessment is an explicit POST-only action for one shortlisted candidate. The
  service repeats tenant authorization and accepts only an active candidate, the
  vacancy's current confirmed requirements, the candidate's current confirmed
  profile, and a non-stale deterministic match run. This one-request-per-entry
  boundary isolates failures and allows a recruiter to continue with other
  candidates without requiring synchronous batch orchestration.
- The request context is capped at 80,000 serialized characters and contains
  source/schema versions, confirmed requirement wording and evidence, confirmed
  candidate facts with exact evidence, and the saved deterministic score/filter
  outcome. It excludes candidate identity/contact data, raw CV text, vacancy
  identity, and protected or sensitive characteristics.
- Every requirement and candidate evidence item receives an application-owned
  opaque ID. The structured response must assess each requirement exactly once as
  `match`, `gap`, or `uncertain`; matches and gaps must cite supplied candidate
  evidence, while missing support must be uncertain. The application rejects
  unknown IDs or incomplete coverage and resolves accepted IDs back to its own
  stored wording, preventing the provider from rewriting source evidence.
- The AI score is a separate 0–100 decision-support value. The application, not
  the provider, derives red below 50, amber from 50 through 74, and green from 75.
  Neither the score nor the band changes hard-filter eligibility, deterministic
  score, rank, or shortlist membership.
- Summaries, explanations, and review focus are bounded and rejected if they
  recommend hiring, rejecting, approving, contacting, or outreach. The result
  can identify what a recruiter should verify; it cannot record a decision.
- After the provider returns, the service locks and rechecks the entry, active
  candidate, current profile, and run freshness. A concurrent profile
  confirmation or matching-input change discards the output without persistence.
- The shortlist displays all immutable assessment versions with evidence-linked
  matches, gaps, uncertainties, and recruiter review focus. A dedicated review
  detail route exposes the same application-owned evidence plus assessment
  version history without changing the snapshot.
- Validated assessment output is persisted separately from its safe
  `AIUsageEvent`. `PROD-003` invokes this same boundary from isolated durable
  tasks without changing the assessment contract.

### Durable background batches

- `BackgroundJob` owns an idempotent recruiter batch request through an
  organization, controlled workflow/scope, SHA-256 idempotency key, aggregate
  counts, creator, and timestamps. `BackgroundTask` stores only controlled
  target/result types and numeric IDs, state, attempt count, expiring lease,
  outcome, and an allow-listed failure code.
- Profile batch creation selects only each active candidate's newest successful
  non-deleted CV when that exact source has no profile version. Any existing
  draft or confirmed profile makes the source reusable; a new corrected CV has a
  new document ID/hash and is separately eligible.
- Reviewed intake may queue the exact newly accepted CV set through the same job
  and task types. Its idempotency key includes the organization plus ordered
  document IDs and hashes; repeating the same set returns the existing job, and
  the worker retains saved-profile reuse and per-target failure isolation.
- Whole-shortlist creation requires a current non-stale run and creates one task
  per entry. The same source set or run resolves to the existing job instead of
  creating duplicate tasks or repeating routine AI work.
- The separate `run_background_worker` process atomically claims one queued or
  expired-lease task, then calls the existing extraction or assessment service.
  A result already saved for the exact source/input snapshot is reused before
  any AI call, covering interruption after domain persistence but before task
  completion.
- One target's provider, authorization, validation, missing-record, or unexpected
  failure is finalized with a content-free category and does not stop other
  targets. Explicit recruiter retry requeues only exceptions; successful targets
  remain complete.
- Job pages resolve candidate names and result links at read time through
  tenant-scoped domain querysets rather than copying identity into operational
  rows. Extraction results are drafts only. Candidate decisions remain
  individually inspectable POST actions, and outreach remains separate.
- Cost, latency, retry, token, and failure aggregation is derived from existing
  safe usage events by `PROD-004`; the job status surface does not duplicate that
  observability scope.

### Recruiter assessment review

- The review queue is a derived view over existing immutable assessments; it
  creates no review decision or duplicate assessment state. It selects only the
  latest assessment version for each surviving shortlist entry while keeping
  older versions reachable from the assessment detail screen.
- The queue repeats tenant authorization, excludes soft-deleted vacancies from
  the normal workspace, and resolves assessments only through organization-
  scoped querysets. Cross-organization queue and detail URLs return `404`.
- The default **Needs attention** scope is the union of pending decisions,
  changed shortlist/profile inputs, evidence-backed gaps, uncertainties,
  confirmed-profile ambiguities, and deterministic unknown-fact review flags.
  Changed inputs are ordered first, followed by pending decisions and evidence
  exceptions. Routine decided assessments remain available through **All**
  instead of being deleted or silently treated as approved.
- Queue currentness is calculated from the existing privacy-preserving shortlist
  signatures and current confirmed profile relationship. No raw CV text,
  candidate contact details, prompt, raw provider response, or protected
  characteristic is introduced into the review surface.
- The detail screen shows the immutable AI score separately from the
  deterministic score, all vacancy and candidate evidence resolved by the
  application, profile ambiguities, changed-input warnings, recruiter review
  focus, and links to every assessment version for the same shortlist entry.
- Queue cards likewise label the AI traffic light as an **AI assessment** signal
  rather than an overall workflow status. The dominant card state is **Needs
  attention**, saved decisions use state labels, and the full review
  recommendation is collapsed to keep multi-candidate queues compact.
- `REV-001` records no approve, reject, revisit, or outreach action. Individual
  decisions are introduced separately by `REV-002`; `PROD-003` feeds this same
  review surface with background whole-shortlist assessment results.

### Human recruiter decisions

- `ReviewDecision` is an immutable numbered event for one `ShortlistEntry` and
  the exact `MatchAssessment` reviewed. It stores only approve, reject, or
  revisit, mandatory bounded recruiter notes, the recruiter actor, and timestamp.
- Decision creation repeats tenant authorization and is POST-only. It accepts
  only the latest assessment version for an active candidate while the confirmed
  profile and privacy-preserving shortlist input signatures remain current.
  Historical or stale assessments remain inspectable but cannot receive a new
  current decision.
- A recruiter may correct a decision only by appending another decision version;
  earlier choices, notes, actors, timestamps, and assessment links remain
  unchanged. The actor is protected from deletion while attributed history
  exists.
- The queue defaults to latest assessments with no decision for that exact
  assessment. It also exposes exception, changed-input, and all scopes, plus
  counts and badges for current approved, rejected, and revisit decisions. A
  decision on an older assessment is not silently applied to a newer version.
- Candidate deletion removes the candidate-specific shortlist, assessments, and
  review decisions together. Cross-organization queue, detail, and decision URLs
  return `404` without disclosing notes or actor identity.
- Decisions do not change deterministic eligibility, rank, score, assessment
  evidence, or traffic-light band. A routine approval may prepare an outreach
  draft after currentness, email, and contact-permission checks, but it performs
  no contact action.

### Approved outreach draft generation

- `OutreachDraft` is an immutable numbered generated snapshot for one
  `ShortlistEntry` and the exact `ReviewDecision` that authorized it. Every
  version records the generating human actor, timestamp, schema version, subject,
  and plain-text body. Candidate deletion removes its draft history with the
  candidate-specific shortlist and review history.
- Generation is an application service reached either by the combined approval
  action or a recovery POST action. The service repeats tenant authorization and
  accepts only the exact latest decision when it is an explicit approval tied to
  the latest assessment while the active candidate, current confirmed profile,
  privacy-preserving shortlist inputs, recorded email, and contact permission
  remain current. Approval and currentness are locked and rechecked after the
  provider returns so a concurrent correction discards the output.
- The minimized structured request contains the organization name, vacancy title,
  and at most eight evidence-backed positive match facts. It excludes candidate
  name/contact data, raw CV text, recruiter decision notes, assessment summary,
  gaps, uncertainties, scores, protected characteristics, prompts, and raw model
  responses. The provider must use an application-owned candidate-name
  placeholder exactly once; the application substitutes the real name only after
  validating the bounded output.
- The output schema allows only a bounded subject and plain-text body, forbids
  extra fields, invented contact details/links, job-offer or hiring-decision
  language, and a missing or repeated name placeholder. Safe AI usage metadata is
  finalized transactionally with the draft; bounded failures create no partial
  draft.
- Recruiters can inspect generated version history and its exact source approval.
  `OUT-001` adds no editing, final draft approval, copy/export, email/platform
  integration, or sending. Those human-controlled actions remain `OUT-002`, and
  sending remains outside the MVP.

### Outreach editing and exact-version external actions

- Generated and recruiter-edited outreach content uses one immutable
  `OutreachDraft` version sequence per shortlist entry. Editing is a deliberate
  recruiter action that copies the latest current draft into a new version with
  its creation method, parent version, actor, and timestamp. It never mutates the
  source version or carries final approval forward.
- `OutreachDraftApproval` is an immutable one-to-one human approval of one exact
  draft version. In the routine composer it is created by the explicit
  **Open in email app**, copy, or export action after automatic safety checks.
  It records the approving recruiter and timestamp without a second notes form
  or compliance checkbox. Only the latest draft can be used, and its source
  recruiter approval, latest assessment, confirmed profile, and shortlist inputs
  must still be current.
- External use additionally requires a recorded candidate email and at least one
  candidate-source record with
  explicit permitted contact. In recruiter language, only **Future roles
  allowed** permits rediscovery outreach; **Application only**, **Do not
  contact**, and **Not confirmed** block it. Every source must have a recorded
  reason for storing data, and a source using consent as that reason must record
  consent as **Given**. Any withdrawn consent still blocks approval. The same
  permission/currentness checks run again before every external action, so a
  later decision correction, new draft, changed evidence, or permission change
  disables manual use while preserving history.
- `OutreachDraftAction` records each email-app, copy, or plain-text export action
  with the exact draft, action type, human actor, and timestamp. The email-app
  endpoint revalidates the exact current candidate email and returns a private
  no-store `mailto:` URL containing the reviewed subject/body. It records a
  handoff, not provider delivery. Copy returns the exact text to the browser
  clipboard workflow. Export returns a private no-store UTF-8 `.txt` attachment
  with a non-identifying filename.
- No action calls an email, ATS, or messaging provider, and no send result is
  claimed. Connected mailbox delivery remains outside approved scope. Candidate
  deletion removes draft, exact-version approval, and manual-action history with
  the candidate-specific shortlist; operator inspection remains read-only in
  Django admin.

## Matching pipeline

1. Normalize and validate vacancy requirements.
2. Apply active candidates explicitly associated with the vacancy.
3. Apply explicit hard filters.
4. Build a deterministic relevance score and bounded shortlist.
5. Send only necessary job and candidate evidence for structured AI assessment.
6. Validate the AI response.
7. Store the validated assessment, schema version, and source versions; finalize
   the separate safe usage event in the same transaction.
8. Present results for recruiter review.

Embedding-based retrieval may be added after the deterministic baseline is measured. It is not required to prove the MVP.

## Privacy and security

- Authorization checks are organization-scoped at the query layer and view/service boundary.
- Candidate documents are private and never served by guessable public paths.
- Pending intake CVs use the same private storage backend and tenant boundaries.
  They have no delivery route and are deleted when accepted or discarded; their
  extracted text and identity proposals are never shown outside the authorized
  review form or copied into operational jobs.
- Upload type, size, package structure, active content, and resource use are
  validated before persistence. Private delivery repeats authorization and
  verifies byte integrity before returning a non-cacheable attachment.
- Logs do not contain raw CVs, contact details, prompts, or model responses.
- AI requests minimize personal data and exclude protected attributes.
- Candidate records include source, permission/consent notes, retention dates, and deletion status.
- Retention dates are presented as delete-or-review dates. They remain blank
  when no organization policy exists; the separately approved CR-002 policy
  work, not an arbitrary application default, will calculate them when possible.
- Retention processing is dry-run by default and only stages due candidates for
  individual review when explicitly applied; it never automatically erases data.
- Deleting a candidate requires a separate request and administrator purge,
  invalidating or removing derived profiles and assessments according to the
  approved workflow.
- Privacy audit summaries retain controlled IDs, actors, actions, and timestamps
  without copying candidate or workflow content.
- Secrets come from environment variables or a secret manager and never from committed files.
- AI failures must not expose provider details or sensitive prompts to ordinary users.
- `DJANGO_ENVIRONMENT=production` disables development fallbacks and requires an
  explicit non-placeholder secret, explicit hosts, debug mode off, HTTPS
  redirects, and secure session and CSRF cookies.
- Production rejects wildcard hosts and non-HTTPS CSRF trusted origins.
- `X-Forwarded-Proto` is trusted only through an explicit setting for a known
  reverse proxy that overwrites the header.
- HSTS is explicit rather than silently enabled; deployment owners must confirm
  stable HTTPS before setting its duration, subdomain, or preload options.

## Reliability

- Imports are idempotent where a stable source identifier exists.
- Reviewed intake serializes organization-local exact-file and identity checks,
  independently validates each file/selected row, and minimizes processed
  temporary payloads.
- File hashes help detect duplicate CVs.
- Relevant vacancy or candidate matching-input changes invalidate deterministic
  shortlist freshness without overwriting historical results.
- AI calls use bounded retries.
- Per-candidate services isolate domain operations. Durable application-owned
  jobs add batch idempotency, expiring-lease recovery, saved-result reuse, and
  per-target exception isolation without changing those services.
- The deterministic shortlist remains inspectable if AI is unavailable.
- Confirmed profiles are reusable across vacancies. The high-volume path uses
  exception-focused review plus background batch profile extraction and
  whole-shortlist assessment generation, while confirmation and final employment
  decisions remain explicit human actions.

## Testing strategy

- Unit tests for parsing normalization, hard filters, scoring bands, and permissions.
- Service tests use the shared fake AI gateway; ordinary tests never make live
  provider calls.
- Shared contract tests exercise both the fake and toolkit-backed adapters for
  normalized input validation and the application-owned result/metadata envelope.
- Integration tests for import-to-review workflows.
- Integration tests for multi-file intake isolation, local identity proposals,
  duplicate prevention, transactional candidate/source/document creation,
  temporary-file minimization, and targeted job idempotency.
- Security tests for cross-organization access and private documents.
- Organization and vacancy integration tests cover administrator-only client
  management, safe add-client return URLs, active-only new assignments,
  historical inactive relationships, and direct-employer mode.
- Managed-SaaS tests cover explicit platform capability, technical-superuser
  separation, atomic first-admin provisioning, tenant-content denial, recruiter/
  administrator management boundaries, shared-account safety, workspace switching,
  last-admin protection, lifecycle actions, and immutable content-free audit.
- A separate synthetic smoke test lives outside ordinary pytest `testpaths`,
  requires `RUN_LIVE_AI_SMOKE=1`, and may make one low-cost billable API request.
- An anonymized/synthetic benchmark set measures ranking stability and explanation quality.
- `EVAL-001` freezes 20 entirely synthetic grounded profiles, 3 vacancies, exact
  deterministic top-five scores, and graded judgments for every candidate/
  vacancy pair. Installation is isolated, refuses overwrite, and produces no AI
  usage event, decision, or outreach action.
- `EVAL-002` measures deterministic and complete-current AI orderings separately
  at cutoff 5. Provider-free tests cover frozen deterministic results, complete
  and partial AI coverage, stale-input refusal, degraded AI ordering, safe JSON,
  and the strict complete-coverage gate.
- `EVAL-003` audits complete-current stored assessment explanations against
  reconstructed application-owned evidence. Provider-free tests cover clean and
  partial coverage, protected terminology, unsupported explicit claims,
  snapshot integrity, citation mismatch, minimized output, and strict gates.
- `DEMO-001` composes the frozen EVAL-001 installer with existing assessment,
  individual-decision, and outreach services. Schema-validated deterministic
  fake-gateway responses keep setup provider-free; the fixture is a workflow
  showcase, not an AI-quality measurement. An outer transaction and private-file
  cleanup preserve all-or-nothing setup, existing slugs are never overwritten,
  and restricted synthetic contact keeps final outreach approval unavailable.
- `scripts/check.py` is the single local and CI quality gate. It includes normal
  and warning-strict deployment checks, production static collection,
  migration-drift detection, tests, lint, formatting, and dependency
  compatibility.
- GitHub Actions runs the locked environment and shared quality gate on every
  pull request and push to `main` across Python 3.11 through 3.14.
## Controlled role and seniority discovery

`CandidateProfile` and `VacancyRequirements` store one controlled role family
and seniority value plus exact source evidence. Provider output is schema-bound;
application validation rejects or downgrades unsupported classifications. There
is no embedding search or unrestricted fuzzy role matching. Matching policy v6
preserves hard-filter precedence and the existing skill score, then uses role
and seniority status only as stable equal-score tie-breakers. These values are
included in input-signature v3 so changed evidence makes historical runs stale.


### Explicit CEFR language eligibility — MT-058

Existing LANGUAGE rules retain recruiter wording as their expected value. A
conservative parser recognizes an explicit language and minimum CEFR level at
evaluation time, without rewriting confirmed requirements. Confirmed profile
language names must match; an explicit, unambiguous candidate proficiency is
compared using A1/A2/B1/B2/C1/C2 ordering. A stated lower level fails the rule.
Vague, absent or conflicting levels and unsupported combined requirements remain
unknown. No CEFR level is inferred from fluent/native/working knowledge.
Non-CEFR rules retain their existing comparison path. Shortlist algorithm v8
invalidates earlier runs through the existing staleness boundary.

MT-058 also adds controlled Hotel reception aliases for explicit hotel
front-desk/reception experience wording. Runtime canonicalization applies to
legacy saved records; the existing unique-requirement boundary removes duplicate
weights while preserving source wording. Generic reception and other customer-
service domains are not treated as hotel experience. Algorithm v8 covers both
policy changes.


### Vacancy-scoped reviews and live job presentation — MT-059

The same assessment review queue accepts an optional authorized vacancy. Both
assessment querysets and draft-profile exceptions are filtered before deriving
counts and priorities. HTTP filters resolve only within the visible tenant's
non-deleted vacancies. Navbar Reviews is the organization-wide entry; vacancy,
assessment and match-run job links provide explicit vacancy context. Next-review
navigation after a decision uses that vacancy scope.

Job detail presents existing durable task states and reloads while work is
queued/running. A terminal job stops polling. The refresh loop pauses for hidden
tabs/expanded details/text selection and cancels on form submission. It never
starts processing, calls AI, edits a decision or changes the durable worker
architecture. Match-run scope is resolved through tenant-scoped querysets before
rendering vacancy/review links.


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
