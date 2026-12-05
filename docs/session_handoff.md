# AI Candidate Matcher — Session Handoff

## Project

AI Candidate Matcher

Current version: `0.1.0.dev0`

## Goal

Continue developing an AI-assisted candidate rediscovery and shortlisting application for small recruitment agencies and employers.

The organization supplies or authorizes the candidate pool. The app does not scrape arbitrary websites. It filters candidates, creates evidence-based AI assessments, requires recruiter review, and generates editable outreach drafts that are copied or exported manually.

## Current status

Sprint 0 through Sprint 6, the user-approved corrective `INTAKE-001` task, and
`EVAL-001` through `EVAL-003` plus `DEMO-001` are complete. Sprint 7 is in
progress. `DIR-001` records the approved focused product direction;
`DEMO-002` is deferred until the revised core workflow reaches an approved
positioning checkpoint.

The user has chosen to complete approved functionality corrections before the
final styling/positioning pass. `DEF-001`, `CR-004`, `CR-005`, and `CR-002` are
now complete, as is `CR-003` in-app client-company management. `CR-001` managed
multi-organization provisioning and membership administration is also complete.
As of 2026-09-21, every finding approved for the manual-review correction pass
has been implemented and no finding remains marked Open. The user confirmed the
final MT-003-V02 candidate action-bar batch, closing that pass. The complete
local quality check remains user-run under the agreed low-output workflow.
`docs/product_direction_plan.md` is the canonical record of the new direction
and staged tasks. `FLOW-001` behavior, acceptance criteria, and implementation
were completed on 2026-09-22; `VAC-001` is now the next activity.
`DIR-002` subsequently records the approved AI-first minimum-effort recruiter
principle and client-readiness refinements. Before a real client is onboarded,
the platform-owner membership gap must be closed, service/data-processing
terms must be legally reviewed, and the existing retention workflow must be
aligned with a 24-month inactive-candidate default suitable for candidates who
may not be reconsidered for months. This is documentation direction only.
The user approved `VAC-001` direction on 2026-09-22: one routine vacancy path
will accept pasted text or a validated PDF/DOCX/TXT vacancy document, run AI
extraction from the primary creation action, show a compact requirements review,
and continue from explicit confirm/open to vacancy-scoped CV upload. Current
code already provides the component creation, AI extraction, immutable draft
history, and atomic confirm/open services. `VAC-001` follows the completed
`FLOW-001` route, so its final handoff now has a real destination.
Use `docs/manual_testing_review.md` for individual implementation/browser-test
states; do not interpret an implemented change as browser-tested or silently
approve proposed scope.

Manual-testing correction `MT-041-S01` is implemented: every response that
began with an authenticated user and returns HTML is private/no-store with
legacy-compatible cache directives. This protects tenant and platform pages
from browser-history restoration after logout while leaving anonymous pages,
static assets, and non-HTML responses unchanged. Cross-browser back/forward and
multi-tab retesting remains the next manual check for this finding.

`FOUND-001` through `FOUND-005` and `DATA-001` through `DATA-005` are complete. The project now has a Django
5.2.17 LTS foundation, a custom user model, organizations, memberships,
constrained administrator/recruiter roles, optional organization-owned client
companies, organization-scoped queryset and authorization helpers, login and
POST-only logout, responsive base templates, organization selection, and a
minimal organization dashboard. It also has strict environment parsing,
fail-closed production configuration, initial migrations, dependency locking,
pytest-django and Ruff configuration, import-isolation tests, one local/CI
quality command, and a Python 3.11–3.14 GitHub Actions matrix. It also has
organization-owned candidate, source/consent, and private candidate-document
models with tenant-scoped querysets, database constraints, retention/deletion
metadata, and Django admin support. Organization-owned vacancies now support an
optional same-organization client and versioned requirement snapshots with
source/schema provenance, structured requirement fields, confirmation metadata,
and immutable confirmed history. Recruiters now have organization-scoped candidate
lists, manual candidate/provenance entry, and validated CSV import with a template,
per-row created/duplicate/invalid reporting, and tenant-local stable-identity
checks. Recruiters can also upload PDF/DOCX CVs through a tenant-safe service that
validates content, applies bounded parsing and archive limits, extracts text,
stores private opaque-path files and hashes, and shows no raw text or storage path
in recruiter HTML. Recruiters can now list and create vacancies from pasted
descriptions, choose an optional organization-owned client, edit normalized
structured requirements, confirm meaningful versions through POST-only human
review, and create numbered correction drafts without changing confirmed
history. A detailed manual test guide and validated synthetic CSV/PDF/DOCX/job
fixtures are included. Vacancy and candidate-profile extraction are available
only through explicit draft actions described below.

A corrective `DATA-005` pass also makes completed CSV imports target the visible
report section and adds recruiter-facing, POST-only vacancy lifecycle controls.
Opening requires confirmed requirements; only draft-to-open, open-to-paused or
closed, paused-to-open or closed, and closed-to-open transitions are accepted.
The follow-up deletion pass added confirmation pages for candidates and
vacancies. `PROD-002` later replaced immediate candidate purge with the staged
request/administrator approval described below. Vacancy deletion still hides and
closes the record while preserving requirement history with deletion actor/time.

`MATCH-001` is also complete. It adds organization-owned normalized skills,
candidate skill evidence, versioned must-have/nice-to-have requirement links,
and typed hard-constraint rules with validated operator/payload combinations.
Unknown candidate facts are forced to remain eligible for recruiter review;
protected characteristics are not rule types. Existing requirements are
backfilled through a data migration, confirmed definitions are immutable, and
correction drafts copy the normalized links and typed rules. Filtering and rule
evaluation are implemented in `MATCH-002`.

`MATCH-002` evaluates only the current confirmed requirements against active
same-organization candidates. It returns inspectable pass/fail/unknown results
with recruiter source wording, expected and observed values, evidence, and an
explanation. Any explicit failure makes the candidate ineligible; missing or
partial evidence remains unknown and eligible for review. A recruiter opens the
vacancy and selects **Evaluate candidates** to see summary counts and paginated
per-candidate rule details. The evaluation does not inspect raw CV text, make an
AI request, or make a hiring decision.

`MATCH-003` is complete. After hard filtering, a recruiter can generate a
persistent, version-labelled shortlist containing at most 20 eligible candidates.
Explicit failures are excluded first. Scoring algorithm v2 gives every
must-have skill two weight units and every nice-to-have skill one, then
apportions exactly 100.00 points across the confirmed requirements. Each visible
score row shows the requirement, recorded candidate skill, evidence, and awarded
points. Missing skill evidence earns no points but is not treated as proof of absence. Runs retain
their requirements and algorithm versions, actor, counts, ranking, and score
breakdown. Generation is POST-only, tenant-scoped, and never makes an AI request
or hiring decision.

`MATCH-004` is complete. Each generated run records versioned SHA-256 signatures
for its confirmed vacancy inputs and active candidate matching facts. When a run
is viewed, an organization-authorized service compares those signatures with the
current requirements and candidate pool. New confirmed requirements, active
candidate additions/removals, candidate deletion, location changes, and
skill/experience/evidence changes clearly mark the historical run stale. Facts
unused by deterministic matching do not trigger false invalidation. Stale scores
remain immutable, regeneration creates a separate run, and pre-signature runs
are explicitly treated as stale.

`DEF-001` is complete. New vacancy and candidate skill links use a small
controlled canonical vocabulary while preserving original source labels and
evidence. Filtering and scoring canonicalize saved records again at comparison
time, so `Python` matches `Python development` without re-extraction. Unknown
terms remain separate, `Java` does not match `JavaScript`, and no unrestricted
substring or automatic AI override was added. Deterministic algorithm v3 keeps
the existing per-skill 2:1 weighting and makes older runs stale until a recruiter
explicitly regenerates them. No model or migration was added.

Typed hard-constraint rules are managed in the normal recruiter application while
a requirements version is still a draft. The editor limits required-skill rules
to saved must-have skills, derives the operator and payload from the selected rule
type, fixes missing facts as `keep for recruiter review`, and uses a separate
delete-confirmation screen. Draft skill changes and confirmation both revalidate
all typed rules atomically. Confirmed rules are visible but immutable, and
corrections copy them into a new draft. The free-text hard-constraint field is
labelled as non-executable notes.

`AI-001` is complete. The plain `ai_gateway` package now owns a toolkit-neutral
protocol, validated result envelope, safe request metadata, bounded application
exceptions, configured factory, and a lazy `ToolkitAIGateway` backed by the
published v1.0.0 Django integration. Toolkit raw/original responses are never
returned through the application contract, underlying provider error text is
suppressed, file logging remains disabled, and no API key or request is required
for startup or ordinary tests. `AI-001` itself introduced no domain prompt or
provider-backed business workflow.

`AI-002` is complete. Recruiters can trigger structured extraction from an
editable requirements draft through the application gateway. The bounded
application-owned schema preserves unknowns, separates explicit must-have and
nice-to-have skills, excludes extra fields, and uses controlled vocabulary for
work mode and employment type. Successful output remains an AI-assisted draft,
synchronizes normalized skills, and never confirms requirements or creates typed
executable rules. Gateway failure and concurrent recruiter edits preserve the
existing draft. Candidate data is not involved; its safe usage metadata and
bounded failures are now recorded separately by `AI-005`.

`AI-003` is complete. Recruiters can trigger candidate-profile extraction from a
successfully parsed CV. The application removes contact and sensitive prefixed
content before the request, applies a bounded extra-forbidding schema, verifies
every returned evidence excerpt against the redacted source, normalizes only
presentation-level document punctuation during that comparison, and stores a new
numbered draft without changing deterministic matching. A separate recruiter
confirmation publishes grounded profile facts and normalized skills. Confirmed
profiles are immutable matching inputs, unknown or non-matching facts remain
eligible for review, and profile confirmation makes affected saved shortlists
stale. Manual candidate-skill assertions are preserved. Raw CV text, prompts,
provider output, contact data, and assessments are not stored or displayed by
this workflow; only the separate safe AI usage ledger retains operational
metadata.

A corrective `AI-003` pass on 2026-08-15 handles schema-valid responses that
paraphrase evidence or attach a fact to an excerpt that does not name it. The
app records that request as a safe application-validation failure and makes
exactly one correction request using the same redacted source plus privacy-safe
field locations, never the failed provider output. The replacement must pass the
unchanged exact grounding checks. A second failure names only bounded schema
areas, saves nothing, and makes no third request. Each request has its own safe
usage event; no migration or toolkit change is required.

The same corrective pass now requires a complete-CV skill scan instead of
favoring only a Skills heading. Explicit narrative competencies are requested
using source-supported wording, so the synthetic Arben profile may contain both
`pytest` and `Automated testing` when both are stated. Related tools, methods,
synonyms, or umbrella skills are never inferred from one another. Exact evidence
validation and separate recruiter confirmation remain unchanged.

`AI-004` is complete. Recruiters can explicitly assess one candidate on a
current deterministic shortlist when that candidate has a confirmed profile.
The bounded structured request uses opaque IDs for confirmed requirements and
candidate evidence, requires every requirement exactly once, requires supplied
evidence for a match or gap, and keeps unsupported facts uncertain. Accepted IDs
are resolved back to application-owned source wording before an immutable
numbered `MatchAssessment` is saved. The app derives the score band, rejects
decision/contact language, and rechecks profile and shortlist freshness after
the provider returns. Assessment versions appear beneath the unchanged
deterministic result with evidence-linked matches, gaps, uncertainties, and
recruiter review focus. Its safe usage metadata and bounded failures are now
recorded separately by `AI-005`; no approve/reject decision, outreach,
background batch, prompt, raw response, identity/contact data, or raw CV text
was added.

`AI-005` is complete. The new `audit.AIUsageEvent` ledger creates one pending
tenant-scoped record after domain preconditions pass and before each configured
AI attempt. Successful vacancy extraction, profile extraction, and assessment
finalize safe request/model/duration/retry/token/cost metadata plus generic
target/result IDs in the same transaction as their domain result. Gateway
failures persist only an allow-listed code and stage; completed output rejected by
application validation may retain safe metadata with one generic validation code.
Completed events are immutable and read-only in Django admin. There are no fields
for prompts, raw responses, provider/validation messages, source text, CV text,
candidate identity, or contact data. Failure metadata not exposed by toolkit
v1.0.0 is left blank rather than inferred. `PROD-004` now reports aggregates over
this ledger while keeping those unavailable fields explicit.

`AI-006` is complete. `ai_gateway.testing.FakeAIGateway` is now the reusable
provider-free test double for all application AI business workflows. It shares
non-blank prompt and Pydantic response-type validation with `ToolkitAIGateway`,
captures normalized calls, supports static/dynamic schema-valid output and
bounded errors, and rejects mismatched test output. Shared contract tests exercise
both adapters and preserve the application-owned result/metadata boundary without
raw responses. A tiny synthetic live structured smoke test lives under
`live_tests`, outside ordinary pytest `testpaths`; it requires
`RUN_LIVE_AI_SMOKE=1`, may incur one provider charge, uses no recruitment or
database data, and is documented separately. No toolkit issue was reproduced.

`REV-001` is complete. Recruiters can open an organization-scoped review queue
that consolidates immutable history to the latest assessment per shortlist
entry. Changed shortlist/profile inputs, evidence-backed gaps, uncertainties,
confirmed-profile ambiguities, and deterministic unknown-fact flags appear
before routine assessments; routine items remain available through **All** and
are never silently approved. A dedicated detail screen shows application-owned
vacancy/candidate evidence, separate AI and deterministic scores, profile
ambiguities, currentness warnings, recruiter review focus, and all immutable
assessment versions. The workflow reuses confirmed profiles and creates no new
model or migration. It adds no decision, background batch, or outreach action.

`REV-002` is complete. Recruiters can record an individual approve, reject, or
revisit decision only from the exact latest assessment while its confirmed
profile and shortlist inputs remain current. Every immutable numbered decision
requires recruiter notes and records a protected human actor and timestamp.
Corrections append history rather than editing it. The queue defaults to pending
decisions and shows current decision counts/status under its other scopes; a
decision tied to an older assessment is not carried onto a newer assessment.
Cross-organization and stale actions are blocked, candidate deletion removes the
candidate-specific decision history, and Django admin is read-only. Decisions do
not change any score/evidence and create no outreach automatically.

`OUT-001` is complete. Recruiters can separately generate an immutable numbered
outreach draft only from the exact latest explicit approval while the linked
assessment, confirmed profile, and privacy-preserving shortlist inputs remain
current. Each generated draft records its source decision, human actor,
timestamp, bounded subject, and plain-text body. The service locks and rechecks
approval/currentness after the provider returns and creates no partial draft on
bounded failure. The minimized request uses a candidate-name placeholder plus
organization-approved vacancy and positive match facts; it excludes candidate
identity/contact data, raw CV text, recruiter notes, gaps, uncertainties, scores,
and protected characteristics. The application substitutes the real name only
after structured safety validation. At the `OUT-001` milestone, recruiters could
inspect version history but could not edit, approve, copy, export, or send a
draft. Safe outreach AI usage metadata is recorded without prompts or model
responses, cross-organization routes are hidden, candidate deletion removes
draft history, and Django admin is read-only.

`OUT-002` is complete. Recruiter edits append immutable numbered draft versions
with parent-version provenance, actor, and timestamp rather than changing
generated or historical text. Separate final approval binds one exact latest
subject/body and records required notes, contact-permission attestation, actor,
and timestamp. Approval and manual use require the source recruiter decision,
latest assessment, confirmed profile, shortlist inputs, and draft version to
remain current. At least one candidate source must explicitly permit contact;
restricted/withdrawn contact or withdrawn consent blocks the workflow. Only the
exact approved current draft exposes clipboard copy or a no-store plain-text
export, and each action records the exact draft, actor, and timestamp. The server
rechecks permission/currentness before returning content. No recipient is chosen,
no provider or AI request is made by these human steps, and nothing is sent.

`PROD-001` is complete. Recruiters can download an original candidate CV only
through an authenticated tenant-scoped attachment route. The application repeats
service authorization, loads no more than the existing upload bound, and verifies
the stored length and SHA-256 before delivery. Private/no-store, no-sniff,
sandbox, same-origin resource, no-referrer, and no-index headers protect the
response; opaque storage paths and extracted text remain hidden. Uploads now
reject filename control/format spoofing, PDF scripts/launch actions/embedded
files, and DOCX duplicate entries, symlinks, active embedded objects, malformed
relationships, and unsafe external package relationships. The final
same-organization duplicate check is serialized before save. No AI, toolkit,
audit view/event, retention scheduler, background task, or observability scope
was added.

`PROD-002` is complete. Recruiters have a tenant-scoped **Privacy & audit**
dashboard with candidate/source/document retention exceptions, missing-date
counts, a staged candidate deletion queue, deleted-tombstone minimization checks,
immutable privacy events, and compact histories over existing AI usage, CSV
source, assessment, decision, outreach-approval, and copy/export records. These
views omit contact fields, CV/source text, prompts, raw responses, decision and
approval notes, and outreach content.

Candidate deletion now requires two explicit stages. An organization member
requests deletion, freezing the candidate from new uploads, extraction, and
matching while preserving data for review. An organization administrator then
either cancels and restores the exact prior active/inactive status or approves a
second irreversible purge. Purge removes private bytes and all candidate-owned
provenance/profile/matching/decision/outreach data, clears temporary request
metadata, and retains only the minimized candidate tombstone plus content-free
request/purge events.

The schedulable `process_retention` command reports only organization slug and
aggregate due count, is dry-run by default, and with `--apply` idempotently stages
candidate-level expiry for the same review queue. It never auto-purges; source
and document expiry remain individually inspectable signals. Private CV download
and vacancy deletion also create controlled audit events. `PROD-002` adds
`audit.0003_auditevent` and
`candidates.0005_candidate_deletion_requested_by_and_more`. It adds no AI or
toolkit change, background queue, cost/latency aggregation, recipient, or send
action.

`PROD-003` is complete. The new application-owned `operations` app stores
durable tenant-scoped `BackgroundJob` and `BackgroundTask` records with
controlled target/result IDs, deterministic idempotency keys, aggregate status,
attempt counts, expiring leases, and content-free failure codes. It adds
`operations.0001_initial`.

From **Candidates**, a recruiter can queue each active candidate's newest
successful CV only when that source has no draft or confirmed profile. From a
current shortlist, one action queues every entry. Repeating the same source set
or match run returns the existing job. The separate
`run_background_worker` command supports continuous, `--once`, `--burst`, and
job-scoped processing. It reclaims expired leases, checks for an already saved
exact-source profile or exact-input assessment before calling AI, and isolates
each target's provider, authorization, validation, missing-record, or unexpected
failure. Explicit retry requeues only exceptions.

The tenant-scoped **Jobs** pages expose compact status and resolve candidate and
result links from current domain records without copying private content into the
queue. Profile results remain drafts requiring evidence inspection and
individual confirmation. Assessment results enter the existing review flow;
approve/reject/revisit and outreach remain separate individual actions.

`PROD-004` is complete. The tenant-scoped **AI usage** page derives aggregate
attempt, outcome, token, cost, latency, retry, model, workflow, safe-failure, and
daily trend reporting from existing minimized `AIUsageEvent` records. Filters
support 7, 30, and 90 days or all time and individual workflows. Metadata
coverage is explicit, and absent provider metadata remains unavailable rather
than being estimated. The report contains no request IDs or private recruitment
content. No toolkit or database migration change was needed.

The shared quality gate also supplies every required HTTPS value to its isolated
production-check subprocess. This prevents a normal development `.env` with
secure cookies disabled from overriding the deployment check.

`PROD-005` is complete. Production now requires explicit PostgreSQL and an
absolute persistent private-media root separate from static assets. Gunicorn,
Psycopg, generic health endpoints, `check_production`, and reference Nginx and
systemd artifacts cover web serving, the separate continuous worker, release
preparation, and safe retention scheduling. The deployment runbook documents
secrets, TLS/proxy trust, migrations/static, monitoring, paired database/media
backups, isolated restore drills, upgrades, rollback, and acceptance checks.
The quality gate also collects static assets under its isolated production
configuration. Local setup now guards `.env` from accidental overwrite. No AI,
toolkit, recruiter-decision, or outreach behavior changed.

`INTAKE-001` is complete. Recruiters can create a tenant-scoped bulk intake with
shared source, lawful-basis, consent, contact-permission, notes, and retention
defaults, then upload several PDF/DOCX CVs for isolated validation. The app
proposes name, email, phone, and header location locally, marks missing/multiple/
filename-derived values for compact review, and sends no identity/contact data to
AI. Exact-file duplicates are rejected before staging, stable-identifier
duplicates block creation, and only explicitly selected edited rows create an
active candidate, `DOCUMENT_UPLOAD` source, and private CV transactionally.

Processed or discarded intake items clear their temporary file, extracted text,
identity/contact proposals, hash, and file metadata. A checked action queues only
the newly accepted CVs through the existing durable profile-extraction job; the
worker still creates evidence-validated drafts only. Profile confirmation, final
candidate decisions, outreach approval, and sending boundaries are unchanged.
`INTAKE-001` adds
`candidates.0006_candidateintakebatch_candidateintakeitem_and_more`; it changes
no AI gateway, toolkit dependency, prompt, or operations schema.

`CR-004` is complete. **Create candidates from CVs** is the primary candidate
action and uses the same reviewed intake for one or several PDF/DOCX files. The
intake screen can apply an optional bounded CSV only through exact
`cv_filename` mappings; missing, repeated, conflicting, and invalid mappings are
reported without fuzzy candidate-name guessing or automatic creation. Manual
**Quick add** requires only a full name plus its prefilled source label and can
validate/attach one CV in the same transaction; CV failure leaves no partial
candidate or source.

Each newly processed intake item now retains a minimized exact link to its
accepted private document after its temporary file/text/identity payload is
cleared. A new intake profile-review screen derives included/excluded rows from
that link and permits one explicit **Confirm all eligible profiles** action only
for grounded drafts with no ambiguity, sensitive-content, changed-source,
lifecycle, missing-link, or newer-confirmed-profile exception. Every included
profile still records its own confirmation actor/time and remains individually
inspectable. Exceptions remain drafts for individual review; no assessment,
approve/reject/revisit decision, outreach, or send action is created. `CR-004`
adds `candidates.0007_intake_accepted_document`; it changes no AI/toolkit,
operations, matching, decision, or outreach contract.

`CR-005` is complete. Quick-add, CSV import, reviewed CV intake, candidate source
review, and outreach now display the stable source values as **Reason for storing
data**, **Consent**, **Allowed contact**, and **Delete or review on**. Consent
defaults to Not recorded, allowed contact defaults to Not confirmed, and the
candidate page makes source assertions inspectable in the normal workspace.

Only Future roles allowed permits this app's rediscovery outreach. Final draft
approval and each later copy/export recheck also require a recorded reason for
every source and Consent = Given whenever consent is that reason. Application
only, Do not contact, Not confirmed, missing reason, withdrawn consent, or
unrecorded required consent remains a clear blocker. CR-005 intentionally leaves
candidate/source/document dates explicit; CR-002 separately owns policy limits
for abandoned intake, jobs, uncommitted workflow history, metadata, and tenant
deletion. No CR-005 model or migration, AI/toolkit, matching, decision, or
sending boundary changed.

`CR-006` is implemented with browser retest pending. Active tenant members can
correct candidate identity/contact fields and source/privacy assertions through
the normal app. Services lock rows, refuse deletion-frozen edits, repeat
tenant-local duplicate checks, and record minimized immutable audit events.
Profile correction creates a separate numbered draft tied to the same unchanged
CV, allows questionable skills to be removed, and reruns the existing schema and
evidence checks. Candidate/profile location conflicts block direct confirmation
and exclude the draft from intake batch confirmation until resolved. The
candidate page uses responsive source cards and shows email, phone, and location.
This adds only `audit.0006_remove_auditevent_audit_event_has_valid_action_and_more`;
it changes no AI gateway, prompt, toolkit, matching, decision, or outreach contract.
Focused correction coverage passed `77` tests, expanded candidate/audit/lifecycle
regressions passed `151`, and the complete quality gate passed all `542` tests
with zero migration drift, clean deployment/static checks, Ruff/formatting, and
compatible dependencies.

`CR-002` is complete. Every organization now has an on-demand versioned
retention policy with conservative 7/90/180/365-day lifecycle defaults and a
30-day organization recovery window. Organization administrators can open a
tenant-scoped retention dashboard, inspect content-minimized dependency counts
and estimated pending-intake bytes, set a legal hold, add group/object
exceptions, and explicitly confirm cleanup. The cleanup service recalculates
eligibility inside its transaction: it minimizes abandoned intake, removes
completed job/task history, deletes only non-current old shortlists with no
decision/outreach, and deletes only complete outreach chains whose every version
was never finally approved/copied/exported. Current and decision-bearing history
stays linked. Candidate expiry retains its separate staged individual-review
workflow. Organization deletion immediately suspends access, remains recoverable
to an active administrator membership through the policy deadline, then a
separate scheduled service verifies private-file removal, deletes the complete
tenant graph, and retains only content-free lifecycle evidence and a numeric
organization tombstone. The daily systemd service runs candidate staging,
dependency cleanup, and expired-organization purge as explicit commands.

`CR-003` is complete. Organization administrators can manage optional agency
client companies under **Organization settings → Client companies** without
Django admin. Create, edit, deactivate, and reactivate actions repeat tenant and
administrator authorization; stable slugs are generated internally. Recruiters
can choose active same-organization clients while creating or editing a vacancy,
while administrators receive a safe add-client return-and-select shortcut. A
deactivated client cannot be newly assigned but remains attached to historical
vacancies and can be retained only on the vacancy already linked to it. Vacancy
editing changes only the display title/client, never the original description or
requirements source snapshots. Direct-employer vacancies remain supported.
Client companies remain internal references, not tenants, candidate owners,
memberships, or accounts. No model or migration was added.

`CR-001` is complete. `User.is_platform_owner` is an explicit capability separate
from Django staff, superuser, and organization membership. Platform owners use a
content-minimized application surface to create an organization and first
administrator atomically, add or link further administrator accounts, manage
administrator membership status, and invoke the existing staged tenant
suspension/recovery workflow. Platform ownership alone still receives `404` from
candidate and other tenant-content routes.

Platform-only pages now use the product logo as Home without rendering redundant
**Organizations** and **Platform** links to the same destination. The **Platform**
link remains visible from a workspace only when the signed-in platform owner also
has an explicit membership there. The organization summary uses **Without
administrator** for the orphaned-tenant count.

The add-administrator flow now detects an existing organization membership during
account lookup, omits the duplicate grant confirmation, and displays the same
validation if a duplicate POST is submitted. Non-field service errors are visible
instead of looking like a silent reload, and **All organizations** provides a
direct return route. The equivalent existing-recruiter flow now provides the same
early duplicate detection and visible service error.

Administrator, recruiter, and hiring-client create/edit forms now use one shared
wide management-panel class. On desktop the switcher and panel align with the
heading and page grid instead of appearing as a narrow centered column; existing
mobile stacking remains in place.

Organization administrators manage recruiter memberships under **Organization
settings → Team members**. New accounts require a validated temporary password;
an existing username is linked without changing its password, identity fields,
global active state, or other memberships. Removing access deactivates only the
one membership. A normal authenticated account-security page lets new users
replace the temporary password. At least one organization administrator must remain active, and
users with several active memberships receive a workspace switcher. Immutable
content-free tenant-management events store only numeric organization/user IDs,
controlled role/action, actor, schema version, and time. Public signup,
invitation/email delivery, billing, and automatic platform-owner tenant access
remain unavailable. CR-001 adds `accounts.0002_user_is_platform_owner` and
`audit.0005_tenantmanagementevent` only.

`EVAL-001` is complete. The strict version-controlled
`eval-001.synthetic-multirole.v1` manifest contains 20 obviously synthetic
candidates, 3 synthetic vacancies, exact deterministic top-five ranks/scores,
and a complete 0–3 relevance judgment for every candidate/vacancy pair. A safe
management command installs it only into a new isolated organization for an
existing active user and refuses to overwrite existing data.

The installer generates private DOCX CVs from the manifest, validates them
through the normal hardened document service, creates schema-valid profiles with
evidence exactly present in each generated document, and confirms those profiles
without a provider call. It creates, edits, confirms, and opens each vacancy
through existing services, generates its deterministic shortlist, and verifies
the frozen expected ranks and scores. Any mismatch rolls back database changes
and removes generated files. Synthetic contacts are empty and contact permission
is restricted. No usage event, assessment, decision, outreach, model, migration,
algorithm, prompt, gateway, toolkit, or production behavior was added or changed.

`EVAL-002` is complete. Its read-only service and management command bind the
frozen manifest to the exact isolated workspace, reject incomplete fixture sets
or stale deterministic runs, and measure each vacancy plus macro quality at
cutoff 5. Metrics are graded nDCG, grade-2-or-3 precision, and expected-top-set
overlap. The unchanged deterministic baseline is `1.0000`, `0.9333`, and
`1.0000` respectively.

AI-assisted ordering is independently derived from each entry's latest current
assessment score; deterministic rank is used only to break equal AI scores.
There is no blended score. A vacancy has AI quality only with 20/20 current
assessments, the macro requires 60/60, and partial or profile-stale coverage is
reported unavailable. The command makes no provider request and its text/JSON
reports contain only dataset identity, organization slug, vacancy codes,
metrics, and counts. It stores no report, usage event, decision, or outreach
action and adds no model or migration.

`EVAL-003` is complete. Its read-only service and management command audit only
the latest assessment tied to each evaluation entry's current confirmed profile
and requirements. The service reconstructs application-owned requirement and
candidate-evidence references, verifies exact stored snapshots and full
requirement coverage, and reports partial coverage as unavailable.

It flags explicit protected/sensitive terminology, unsupported measured or
quoted claims, and match citations without direct lexical support. Reports are
limited to dataset identity, organization slug, synthetic vacancy/candidate
codes, assessment versions, safe locations/codes, and counts; provider text and
source evidence are never copied. The command makes no provider request and
changes no score, assessment, decision, or outreach action. New assessment
output with explicit protected/sensitive language is rejected before persistence;
lower-confidence support findings remain individually inspectable review signals.

`DEMO-001` is complete. `prepare_demo` installs the frozen EVAL-001 workspace
under a new slug, refuses overwrite, and uses normal application services with
schema-validated deterministic fake-gateway output. It creates 20 current V01
assessments, three individual recruiter decisions, and one unapproved outreach
draft without a provider/network request. Synthetic contact permission remains
restricted, so final approval, copy/export, and send remain unavailable. The
walkthrough and four authenticated-page reference screenshots are in
`docs/demo.md` and `docs/demo/screenshots/`. This fixture demonstrates workflow
state and safety boundaries, not live-model quality.

## Recruiter-efficiency requirement

Do not treat the current per-candidate generation actions as the final high-volume UX.
Confirmed profiles are reusable across vacancies and should be re-extracted only
for new or corrected source/profile data. `REV-001` now provides a compact queue
emphasizing gaps, ambiguities, changed facts, and evidence exceptions.
`PROD-003` adds resumable background batch profile extraction and one
whole-shortlist assessment action with per-candidate failure isolation. Existing
profiles and exact-input assessments are reused, interrupted leases are
reclaimable, and safe job status plus explicit exception retry are available.
Profile drafts still require individually inspectable evidence and explicit
confirmation. CV-first intake may confirm all clean eligible drafts only after an
explicit included/excluded review; each confirmation remains an individual
version with actor and timestamp, and exceptions stay individual. Final
approve/reject/revisit decisions remain individual recruiter actions with notes,
actor, and timestamp, and outreach remains separate.

`FLOW-001` was implemented on 2026-09-22. Routine intake now starts from an open
vacancy and requires only CV upload. It records automatic provenance, a separate
`CandidateVacancyConsideration`, and **This vacancy only** contact scope;
vacancy-related outreach accepts that scope only when the linked source has an
organization-approved processing basis. Generic pool intake remains available.
Exact documents and unambiguous active identities are reused without duplicating
the candidate, while conflicts remain blocked. Automatic candidate review dates
remain blank until `RET-001` defines meaningful-activity retention.

The next activity is `VAC-001`: compose pasted text or one validated vacancy
document, AI extraction, compact review, confirm/open, and the completed
vacancy-scoped CV upload destination.

The product-direction sequence is recorded in
`docs/product_direction_plan.md`. `FLOW-001` is complete; continue to review
later tasks before their implementation. `DEMO-002` remains deferred until the
revised workflow reaches an approved positioning checkpoint.

## Required instructions

1. Read `AGENTS.md` completely.
2. Read `docs/project_state.md`, `docs/roadmap.md`,
   `docs/product_direction_plan.md`, `docs/product_spec.md`,
   `docs/architecture.md`, `docs/toolkit_integration.md`, and
   `docs/toolkit_feedback.md` before changing anything.
3. Inspect the repository; do not assume files or APIs exist.
4. Implement only the next approved roadmap task.
5. Do not redesign, skip ahead, or expand scope without a concrete reason and user approval.
6. Keep the application separate from Python AI Toolkit.
7. Initially install the published `python-ai-toolkit[django]==1.0.0` package.
8. Do not copy or edit toolkit source inside this repository.
9. Record suspected toolkit improvements in `docs/toolkit_feedback.md`; treat them as unverified until reproduced.
10. Keep recruitment decisions human-controlled and exclude protected characteristics from matching.

## Current verification

`PROD-005` verification completed on 2026-08-15:

- Focused environment, health, deployment-command, artifact, and foundation set:
  `42 passed`.
- Complete `python scripts/check.py` quality gate: `441 passed`.
- Django system/deploy checks passed; migration drift is zero; Ruff lint passed
  and all `172` files are formatted; production static collection passed; all
  `35` installed packages are compatible.
- `PROD-005` adds no migration. All existing migrations apply cleanly from an
  empty database, the follow-up migration plan is empty, and drift is zero.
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
  applies successfully after the existing migrations, the follow-up migration
  plan is empty, and model-to-migration drift is zero. No `operations`, AI,
  toolkit, or other app migration was added.

The focused command is:

```text
uv run pytest -q tests/test_candidate_bulk_intake.py tests/test_candidate_intake.py tests/test_candidate_documents.py tests/test_background_jobs.py tests/test_manual_testing_fixtures.py
```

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

The focused command is:

```text
uv run pytest -q tests/test_evaluation_dataset.py tests/test_matching_shortlist.py tests/test_matching_staleness.py tests/test_candidate_ai_extraction.py tests/test_candidate_documents.py
```

`EVAL-002` verification completed on 2026-08-17:

- Focused evaluation-measurement, dataset, deterministic-shortlist, staleness,
  and AI-assessment set: `60 passed`.
- Complete `python scripts/check.py` quality gate: `461 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `187`
  files are formatted; all `35` installed packages are compatible.
- EVAL-002 adds no migration. Every existing migration is applied, the follow-up
  migration plan is empty, and model-to-migration drift is zero.

The focused command is:

```text
uv run pytest -q tests/test_evaluation_measurement.py tests/test_evaluation_dataset.py tests/test_matching_shortlist.py tests/test_matching_staleness.py tests/test_match_ai_assessment.py
```

`EVAL-003` verification completed on 2026-08-18:

- Focused explanation-review, ranking-measurement, dataset, shortlist,
  staleness, and assessment set: `65 passed`.
- Complete `python scripts/check.py` quality gate: `466 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `191`
  files are formatted; installed dependency compatibility passed.
- EVAL-003 adds no migration. Every existing migration applies from an empty
  database, the follow-up migration plan is empty, and model-to-migration drift
  is zero.

The focused command is:

```text
uv run pytest -q tests/test_evaluation_explanation_review.py tests/test_evaluation_measurement.py tests/test_evaluation_dataset.py tests/test_matching_shortlist.py tests/test_matching_staleness.py tests/test_match_ai_assessment.py
```

`DEMO-001` verification completed on 2026-08-20:

- Focused demo, dataset, explanation-review, recruiter-review, and outreach-
  workflow set: `30 passed`.
- Complete `python scripts/check.py` quality gate: `470 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `195`
  files are formatted; installed dependency compatibility passed.
- DEMO-001 adds no migration. Every existing migration applies, the follow-up
  migration plan is empty, and model-to-migration drift is zero.

The focused command is:

```text
uv run pytest -q tests/test_demo.py tests/test_evaluation_dataset.py tests/test_evaluation_explanation_review.py tests/test_recruiter_review.py tests/test_outreach_workflow.py
```

`DEF-001` verification completed on 2026-08-24:

- Focused canonical-skill, matching-model, hard-filter, shortlist, staleness,
  vacancy-extraction, profile-extraction, and evaluation-dataset set: `138 passed`.
- Complete `python scripts/check.py` quality gate: `481 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `199`
  files are formatted; installed dependency compatibility passed.
- DEF-001 adds no migration. Every existing migration is applied, the follow-up
  migration plan is empty, and model-to-migration drift is zero.

The focused command is:

```text
uv run pytest -q tests/test_skill_canonicalization.py tests/test_matching_models.py tests/test_matching_filtering.py tests/test_matching_shortlist.py tests/test_matching_staleness.py tests/test_vacancy_ai_extraction.py tests/test_candidate_ai_extraction.py tests/test_evaluation_dataset.py
```

`CR-004` verification completed on 2026-08-24:

- Focused unified-intake, bulk-intake, manual/CSV intake, private-document,
  profile-extraction, background-job, filtering, shortlist, staleness, review,
  decision, outreach, and retention set: `190 passed`.
- Complete `python scripts/check.py` quality gate: `488 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `203`
  files are formatted; installed dependency compatibility passed.
- CR-004 adds `candidates.0007_intake_accepted_document`. It applies after every
  existing migration, the follow-up plan is empty, and model-to-migration drift
  is zero. No AI, toolkit, operations, matching, or outreach migration was added.
- The exact restricted final ZIP installed from `uv.lock` in a clean extraction,
  applied every migration from an empty database through `candidates.0007`,
  reported an empty follow-up plan and zero drift, and passed the same complete
  `488`-test quality gate.

The focused command is:

```text
uv run pytest -q tests/test_candidate_unified_intake.py tests/test_candidate_bulk_intake.py tests/test_candidate_intake.py tests/test_candidate_documents.py tests/test_candidate_ai_extraction.py tests/test_background_jobs.py tests/test_matching_filtering.py tests/test_matching_shortlist.py tests/test_matching_staleness.py tests/test_recruiter_review.py tests/test_review_decisions.py tests/test_outreach_workflow.py tests/test_audit_retention.py
```

`CR-005` verification completed on 2026-08-25:

- Focused privacy/source forms, manual/CSV intake, reviewed bulk intake,
  CV-first confirmation, outreach approval, and retention set: `64 passed`.
- Complete `python scripts/check.py` quality gate: `495 passed`.
- Django system and warning-strict deployment checks passed; production static
  collection passed; migration drift is zero; Ruff lint passed and all `205`
  files are formatted; all `35` clean-environment packages are compatible.
- CR-005 adds no migration. The current plan is empty and model-to-migration
  drift is zero.
- The restricted ZIP installed from `uv.lock` in an empty extraction, applied
  every migration from an empty database through `candidates.0007`, reported an
  empty follow-up plan and zero drift, and passed the same complete `495`-test
  quality gate.

The focused command is:

```text
uv run pytest -q tests/test_candidate_privacy_fields.py tests/test_candidate_intake.py tests/test_candidate_bulk_intake.py tests/test_candidate_unified_intake.py tests/test_outreach_workflow.py tests/test_audit_retention.py
```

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
  all existing migrations; the follow-up plan is empty and model-to-migration
  drift is zero.

The focused command is:

```text
uv run pytest -q tests/test_data_lifecycle.py tests/test_audit_retention.py tests/test_dashboard.py tests/test_organization_permissions.py tests/test_background_jobs.py tests/test_matching_shortlist.py tests/test_outreach_workflow.py
```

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

The focused command is:

```text
uv run pytest -q tests/test_client_company_management.py tests/test_organization_permissions.py tests/test_dashboard.py tests/test_vacancy_models.py tests/test_vacancy_intake.py tests/test_matching_staleness.py
```

`CR-001` verification completed on 2026-08-27:

- Focused managed-SaaS and affected tenant/lifecycle regression set: `140 passed`.
- Complete quality gate: `534 passed`; Django system/deploy checks, static
  collection, migration drift, Ruff over `218` files, and dependency
  compatibility all passed.
- Adds `accounts.0002_user_is_platform_owner` and
  `audit.0005_tenantmanagementevent`; both apply successfully with an empty
  follow-up migration plan.

The focused command is:

```text
uv run pytest -q tests/test_managed_saas.py tests/test_identity_models.py tests/test_organization_permissions.py tests/test_dashboard.py tests/test_client_company_management.py tests/test_data_lifecycle.py tests/test_candidate_intake.py tests/test_candidate_bulk_intake.py tests/test_candidate_unified_intake.py tests/test_vacancy_intake.py tests/test_audit_retention.py
```

`MT-041-S01` verification completed on 2026-08-30:

- Focused authenticated-cache, logout, health, private-document, and outreach
  response set: `66 passed`.
- Complete quality gate: `545 passed`; Django system/deploy checks, static
  collection, zero migration drift, Ruff over `224` files, and dependency
  compatibility all passed.
- No migration was added. Cross-browser history and multi-tab behavior still
  require the manual retest documented in `docs/manual_testing_guide.md`.

The focused command is:

```text
uv run pytest -q tests/test_dashboard.py tests/test_production_operations.py tests/test_candidate_documents.py tests/test_outreach_workflow.py
```

`MT-025-F01` verification completed on 2026-09-01:

- Official `gpt-5.4-mini` rates are configured in both environment examples at
  `$0.75` input and `$4.50` output per one million tokens.
- Django maps the two explicit values together. The gateway suppresses toolkit
  cost metadata when either rate is absent, preventing the toolkit v1.0.0
  placeholder zero table from implying that live AI usage is free.
- Focused coverage: `86 passed`. Complete quality gate: `547 passed`; system and
  deployment checks, static collection, zero migration drift, Ruff over `224`
  files, and dependency compatibility all passed. No migration was added.

The focused command is:

```text
uv run pytest -q tests/test_foundation.py tests/test_environment.py tests/test_deployment_artifacts.py tests/test_ai_gateway.py tests/test_ai_gateway_contract.py tests/test_ai_usage_events.py tests/test_ai_usage_reporting.py
```

`MT-025-U01`, `MT-025-V01`, and `MT-025-C01` are implemented. The AI usage
report now has four primary metrics, a compact operational strip, collapsed
technical details, readable token/cost/latency values, and plain failure labels.
Focused usage/ledger/retention coverage passed `19` tests. The complete quality
gate passed `548` tests plus system/deployment checks, static collection, zero
migration drift, Ruff, formatting, and dependency compatibility. Browser layout
retesting remains pending; no model or migration was added.

`MT-026-U01` and `MT-026-V01` are implemented. The privacy dashboard now leads
with an actionable missing/due/deletion/integrity list, links missing retention
dates to candidate detail, uses a compact four-value status strip, and suppresses
empty due-date panels. Focused coverage passed `11` tests and the complete
quality gate passed `548` tests plus all checks. Browser retesting remains
pending; no migration was added.

The remainder of the MT-027 page-level pass is implemented: styled responsive
policy/exception fields, a compact empty/non-empty preview, no purge control for
an empty plan, plain deletion wording, and **Back to Privacy & audit**. Future
manual-review work should complete behavior, wording, responsive styling, tests,
and documentation per screen before producing a handoff ZIP.

`MT-026-U02` and `MT-026-C01` are implemented. The former six workflow-history
cards are one newest-first, activity-type-filtered table with 25 rows per page.
Plain activity/result labels lead; IDs remain secondary audit references and no
private workflow content is added. Activity result and 7/30/90/all-time filters
are also bounded and preserve pagination. Focused coverage passed `6` tests and
the full quality gate passed `549` tests plus all checks. Browser retesting
remains pending; no migration was added.

The activity filter row received a follow-up responsive styling correction. A
stale test/source overlay was also repaired so the previously approved report
boundary is consistent again: organization administrators see and access AI
usage and privacy/audit; recruiters do not see the links and receive `403` from
direct report URLs. Focused role/report coverage passed `35` tests; all `549`
project tests and the remaining lint, formatting, and migration checks passed.

`MT-027-U01` is implemented. Retention-exception creation now derives a single
grouped target selector from eligible records in the active organization and
retains explicit whole-group choices. Raw IDs are not accepted, and forged
cross-tenant/cross-scope values fail validation. Browser retesting remains
pending. Focused lifecycle coverage passed `9` tests; all `550` project tests
and final lint, formatting, and migration checks passed. No migration was added.

`MT-028-S01/S02/C01/V01/S03` are implemented as one screen-level pass. The
organization-specific suspension page uses a responsive danger card, exact
tenant phrase, recovery duration/deadline, and legal-hold/exception explanation.
The transaction still recalculates the actual purge deadline. Browser retesting
remains pending; no migration was added.

## Immediate next action

MT-029 platform organization-list corrections are implemented: orphaned active
tenants show **Needs administrator**, the table separates active and total
memberships, and responsive search/status filters plus pagination are covered by
tests. Browser testing passed on 2026-09-03.

MT-030 platform administrator access changes now require a review page naming
the person and organization. Removal shows the remaining administrator count,
cannot proceed for the final active administrator, and explains separate
platform-owner workspace membership. Browser retesting remains pending.

MT-030 browser testing passed on 2026-09-03. MT-031 now provides explicit
**Add existing account** and **Create new account** paths. Existing users are
identified before the grant POST, while new-user fields use creation-specific
autocomplete and reject existing usernames. Invitation/password-setup work is
still open; no migration was added.

The interim managed-account password safeguard is implemented. New managed
users receive `must_change_password=True`; middleware permits only password
change, its completion page, and logout until the password is replaced. The
custom password-change view clears the gate after success. Existing linked
accounts remain unchanged. Apply migration
`accounts.0003_user_must_change_password`; expiring invitations remain future
work.

MT-032 organization provisioning is implemented with explicit existing/new
first-administrator modes, numbered sections, an editable live workspace-slug
preview, duplicate-slug validation, and concise post-creation guidance. Browser
retesting remains pending; no additional migration was added.

MT-032 browser testing passed on 2026-09-03. MT-033 settings-hub wording and
layout are implemented: **Hiring clients** is organization-neutral, while its
three administration cards share a balanced desktop row and stack responsively.
Browser retesting remains pending.

MT-034 recruiter removal/restoration now requires a scoped confirmation naming
the account, organization, and candidate-data impact. Team membership labels no
longer imply global account state, email is shown when available, and cross-
tenant membership IDs return 404. Browser retesting remains pending.

MT-034 browser testing passed on 2026-09-03. MT-035 recruiter onboarding now
separates new account creation from verified existing-account access grants,
with the same reusable forms and responsive interaction used for administrators.
The mandatory first password change is active; email invitations remain future
work. Browser retesting remains pending.

MT-035 browser testing passed after the account-mode switch was aligned to the
centered form. MT-036 now uses **Hiring clients** throughout the list and adds a
scoped deactivation/reactivation confirmation with linked-vacancy impact.
Browser retesting for MT-036 remains pending.

MT-036 browser testing passed on 2026-09-05. Navbar spacing now remains compact
when role-only links are absent. MT-038 accepts and validates domain-only hiring-
client websites, stores normalized HTTPS URLs, displays hostnames, and completes
the hiring-client terminology/status styling pass. Browser testing passed on
2026-09-05.

The crowded password/sign-out links are now grouped in a named account menu.
Self-service password recovery uses Django's generic one-time email flow and
clears `must_change_password` after a successful reset. Production must configure
the documented SMTP environment values before browser/email-provider acceptance.
The account icon menu closes on outside click and Escape, and the reset-complete
button no longer shares the confirmation text's line box. Browser retesting of
these two visual corrections remains pending.

MT-039 vacancy details now use labelled client/status metadata and one primary
next action chosen from pending draft, latest shortlist, or candidate evaluation.
Correction controls are colocated with requirements and deletion is in a separate
danger zone. Browser testing passed on 2026-09-06.

MT-040 adds current/new password visibility controls and safe origin-aware
Cancel/Continue navigation. The first-login mandatory form omits Cancel, and
external return destinations are rejected. Browser testing passed on 2026-09-06;
no migration was added. Sign-in and reset setup now reuse password visibility,
and successful logout displays a signed-out confirmation. Those additions still
need browser retesting.

MT-004/MT-005 now combines initial batch creation and CV staging in one submit.
The upload-first responsive form has removable file summaries, grouped shared
settings, progress steps, server-side empty-upload rejection, compact empty
metrics, collapsed optional CSV mapping, and filename-specific safe failures.
Browser retesting remains pending; no migration was added.

MT-006 identity review now uses responsive candidate cards instead of a wide
editable table. It adds direct Ready/Needs review/Possible duplicate states,
filename truncation with full hover text, compact metrics for non-empty batches,
severity-styled notices, **Select all ready**, a live selection count, and a
disabled zero-selection action. The existing server-side empty-selection and
duplicate safeguards remain unchanged. Browser retesting is pending; no migration
was added.

The MT-005 compact non-empty summary and MT-006 card layout, filename handling,
direct state labels, and background-profile wording passed Chrome browser review
on 2026-09-07. The zero-selection primary action now also has an explicit muted
disabled treatment. The selection interaction still needs one short browser click
check.

That selection interaction passed on 2026-09-07. Candidate review now precedes
repeat data-entry controls: repeat upload is a collapsed **Add more CVs** tool,
and exact-filename spreadsheet mapping is a collapsed advanced tool whose copy
distinguishes it from direct CSV candidate import. Empty open batches still show
the full primary upload surface. This hierarchy needs a browser retest.

MT-007 successful CSV-to-CV mapping now redirects to the normal batch detail URL
with a capped one-time session report. Refreshing the result page performs only a
GET and cannot reapply the CSV. The report omits **Details** when every row maps,
but retains explanations for mixed outcomes. Browser retesting is pending; no
migration was added.

The same 2026-09-27 browser pass found that corrected requirements on an open
vacancy attempted another open and returned **already open**. The confirmation
service is now idempotent for an open vacancy, and the compact review uses
**Confirm changes** wording while refreshing the shortlist. The duplicate
**Open advanced editor** path was removed from routine review: less-common
requirements are editable in the collapsed section on the same page, with only
custom eligibility rules retaining a specialized advanced link.

The 2026-10-02 vacancy videos led to a further routine-flow simplification.
Vacancy creation now exposes only **Analyze vacancy with AI** and Cancel; the
no-AI draft button is gone. Success and bounded AI failure both open one compact
**Review vacancy** page. Essentials, eligibility, additional details,
uncertainties, original input, and the final action use one consistent width.
New vacancies have one **Save vacancy and add candidates** action; corrections
to open vacancies have one **Save vacancy changes** action. The separate
intermediate save, confirm-without-upload, and custom-editor link are absent from
the routine page. Vacancy creation and password change also use the shared wide
form alignment.

The same review found that vacancy candidates showed only generic candidate
status, hiding profile confirmation. Vacancy detail now has a **Matching
profile** column linking draft profiles directly to evidence review and
confirmation, identifying confirmed versions, and routing missing profiles to
preparation. No confirmation is automated.

The MT-006 selection controls and review-first hierarchy, including collapsed
repeat upload and advanced mapping placement, passed Chrome browser testing on
2026-09-07. Severity-styled upload notices still need a separate visible retest.

MT-007 Post/Redirect/Get and its all-success report passed Chrome testing on
2026-09-07. MT-008 now derives profile review state from the linked background
task and profile: Processing, Ready to confirm, Needs individual review, or
Already confirmed. The intake and confirmation surfaces no longer call queued
work excluded, confirmation remains limited to ready drafts, and collapsed intake
tools show rotating chevrons. The queued **Processing** state passed Chrome testing
on 2026-09-07.

MT-009 now gives the job detail a six-state compact summary, explicit UTC
last-updated time, a GET-only **Refresh status** action, restrained semantic status
pills, and a smaller safety note. **Back to intake** appears only when all
candidate-document tasks can be traced to one tenant-scoped intake batch. Focused
coverage verifies queued and running totals, the safe backlink boundary, and tenant
isolation. Chrome browser testing passed on 2026-09-07.

MT-010 now uses the existing durable job timestamps to show a compact UTC processing
timeline: queued, started, completed, and duration. Running work displays elapsed
time and **In progress**; work that has not started does not receive fabricated
timing values. Focused coverage fixes the duration at 65 seconds and verifies the
rendered `1 min 5 sec` result. Chrome browser testing passed on 2026-09-07.

MT-011 now treats candidate profile review as one evidence-first task. Unknown facts
are rendered as compact tags, core values use aligned fact cards, exact repeated
evidence is replaced by **Matches CV wording**, and different excerpts keep a labelled
evidence block. Empty ambiguity panels and meaningless all-unknown skill-year columns
disappear, empty qualification cards are omitted, version states use badges, and
confirmation/correction actions follow the evidence. Re-extraction now explains that
it invokes AI and creates a new draft. The correction form is a full-width
responsive grouped layout with optional evidence collapsed and each retained-skill
checkbox directly beside its name and CV excerpt.
Focused detail/correction coverage passes; browser retesting is pending and no
migration was added.

MT-011-V07 is implemented on 2026-09-08 following the supplied correction-button
video. A scoped CSS selector prevents generic panel defaults from narrowing and
centering only the sections; panels and actions now share the full form width,
and the buttons can wrap. The new selector regression failed before the fix and
passes afterward. No migration, dependency, template, or business-service change
was needed. The user subsequently confirmed the button alignment; MT-011-V07 is
resolved. Continue the manual-review checklist before DEMO-002.

MT-011-V07 verification: focused corrections `13 passed`; complete
`uv run python scripts/check.py` gate `585 passed`, including system/deployment
checks, static collection, no migration drift, Ruff lint/formatting, and
dependency compatibility. No live AI call was made.

MT-012 resumed after the environment interruption and is implemented on
2026-09-15. The profile-confirmation review now shows saved skill/fact and
location-conflict counts and correct singular/plural wording throughout. The
compact summary was already implemented during MT-008; its stale Open finding
is reconciled without rebuilding it. CR-006 remains the conflict-safety boundary;
new regression coverage checks that two clean profiles confirm with individual
actor/time while a conflicting profile remains a draft, and that a conflict-only
POST is blocked. No migration, dependency, AI, or matching change was added.

MT-012 verification: focused intake/correction tests `24 passed`; full suite
`587 passed`; Django system/deployment, static collection, and migration-drift
checks passed. Ruff found one long test-data line after the suite; wrapping the
string preserved its value, and rerun lint, formatting (226 files), and dependency
compatibility (35 packages) passed. No live AI request ran.

MT-012 browser evidence received on 2026-09-15 passes the desktop summary,
singular wording/confirmation, and ambiguity-exclusion flow. Intake #14 shows
Arben confirmed while Amina remains in individual review; intake #15 shows one
confirmed profile and no drafts awaiting confirmation. Do not report this as a
location-conflict test: the displayed conflicts are zero, and Amina's reason is
ambiguities. Location-conflict and two-clean-profile browser checks remain pending.

MT-013-V03/U02 are implemented: labelled multiline source notes with escaped HTML
and long-value wrapping, plus direct intake links derived only from created items
for this candidate in the current organization. No origin is guessed for manual
or CSV-only candidates. No migration, dependency, AI, or source-edit behavior change.

The patch also stabilizes one pre-existing bulk-intake duplicate-file test found
during the full gate: both uploads now share exact DOCX bytes rather than building
archives whose timestamps can differ. Production duplicate detection is unchanged.

MT-013 verification: focused correction/unified-intake coverage `25 passed`;
the corrected duplicate test passed individually. Final full quality gate passed
with `588 passed`, Django system/deployment/static checks, no migration drift,
Ruff lint/formatting, and dependency compatibility. No live AI calls. The user
confirmed MT-013's notes and intake link on 2026-09-15; V03/U02 are resolved.

MT-014-U01/V01 are implemented: the empty vacancy card contains the sole **Add
vacancy** action beside its guidance and a decorative briefcase icon. Populated
lists retain the action in the heading. Existing styles, authorization, and
creation routes are reused; there are no migration, dependency, or service changes.

MT-014 verification: focused vacancy-intake coverage `29 passed`; complete
`uv run python scripts/check.py` passed with `588 passed`, successful system and
deployment checks, static collection, no migration drift, Ruff lint/formatting,
and dependency compatibility. No live AI call ran. Browser acceptance is pending.

The supplied video reviewed on 2026-09-16 passes MT-014's desktop empty-state
layout, icon, and creation-link flow. It does not demonstrate the populated
list, keyboard, or narrow-window checks. The user requested correction of the
creation heading's left offset and continuation with MT-015.

MT-015-C01/C02/V01 are implemented: the create/edit vacancy heading now aligns
with the centered 720px form panel; creation uses Hiring client (optional), No
hiring client (direct employer), and Job description. Editing keeps consistent
hiring-client wording. No model, migration, dependency, or service behavior change.

MT-015 verification: vacancy-intake coverage `29 passed`; the complete quality
gate passed with `588 passed`, successful system/deployment/static checks, no
migration drift, Ruff lint/formatting, and package compatibility. No live AI
calls ran. The user confirmed MT-015 on 2026-09-16; C01/C02/V01 are resolved.

MT-016's first focused slice fixes U05/F02/V02. The requirements editor now has
**Save and review**, which validates and saves before opening a dedicated review
route. The review shows original source, every draft field, notes, ambiguities,
and filtering rules before its final POST-only confirm action, with Edit draft
available. Vacancy detail links to this review rather than confirming immediately;
failed confirmation returns to the preview. No model, migration, dependency, AI,
matching, tenant-scope, immutability, or audit behavior change was introduced.

MT-016 approval-boundary verification: focused vacancy-intake coverage
`31 passed`; full quality gate `590 passed` with Django system/deployment/static
checks, zero migration drift, Ruff lint/formatting, and dependency compatibility.
No live AI calls. Browser acceptance remains pending; U01–U04, V01, F01, and U06
remain open and must not be reported as fixed by that patch. The user confirmed
the approval-boundary browser flow on 2026-09-16; U05/F02/V02 are resolved.

The next MT-016 slice implements U01/C01 and rule creation under U02. **Other
requirements** holds notes that do not filter; **Eligibility rules** is used on
the editor, preview, vacancy detail, standalone edit/delete, messages, and table.
The rule builder is inside the requirements form and JavaScript progressively
shows only required skill, minimum years, or required value for the selected
criterion. One Add eligibility rule submission validates and atomically saves
draft edits, canonical skill links, and the rule, including newly typed must-have
skills. Invalid rule input rolls everything back. The existing model, filtering
logic, tenant checks, immutable confirmation, and audit rules are unchanged.

Eligibility-rule verification: focused hard-constraint editor/vacancy-intake
coverage `46 passed`; full quality gate `593 passed` with Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI call ran. Browser acceptance is pending; U03, V01, F01, U04, and U06
remain open.

The next supplied browser recording confirms that structured draft edits and the
new rule save together. It also exposes MT-016-F03/V03. The unused rule-reason
textarea's HTML `required` state blocks **Save draft** and **Save and review**, and
the editor heading/AI callout are wider than the source panel/form. The correction
makes the reason optional only at the browser-widget layer, then raises a specific
server error when **Add eligibility rule** actually validates a blank reason. A
shared `requirements-page-block` class aligns the heading, source, AI callout, and
form at the centered 820px editor width. Focused tests pass with `48 passed`; the
complete quality gate passes with `595 passed`, Django system/deployment/static
checks, no migration drift, Ruff lint/formatting across 226 files, and compatible
dependencies. No live AI call ran. Ask the user to retest both ordinary save
actions plus desktop/narrow widths.

The user confirmed MT-016-F03/V03 and asked to continue. The current slice
implements MT-016-U03/U04 and the compact V01 editor pass. Structured skills,
experience, location, work mode, language, education, certification, and
employment values now expose **Required for eligibility** controls. Saving the
draft synchronizes exact current-value rules atomically, deletes an unchecked
dependent skill rule when its must-have value is removed, and preserves unrelated
custom rules. JavaScript keeps newly typed list values selectable before save.
Skill rows show preserved source wording and canonical matching identity. The
form is grouped and wider on desktop with sticky save controls; the advanced
custom-rule builder is collapsed and the layout stacks below 900px. No schema,
migration, dependency, AI, filtering, tenant, or confirmed-version behavior
changed. Focused tests pass with `52 passed`; run the full quality gate, package
the changed files, refresh the full ZIP, and request browser confirmation. The
complete quality gate subsequently passed with `599 passed`, Django system/
deployment/static checks, no migration drift, Ruff lint/formatting across 226
files, and compatible dependencies. No live AI call ran.

The next supplied browser recording confirms that the structured toggles save
properly and canonical matching identities are visible, resolving U03/U04. The
user reported the layout as messy. A presentation-only V01 refinement groups the
must-have editor with its eligibility choices, compacts skill identity rows,
replaces the compressed six-column saved-rule table with labelled two-row rule
cards, and aligns the custom-rule criterion with its active value field. No data,
validation, rule-sync, filtering, model, migration, or dependency behavior
changes. Focused coverage passes with `52 passed`; the complete quality gate
passes with `599 passed`, Django system/deployment/static checks, no migration
drift, Ruff lint/formatting across 226 files, and compatible dependencies. No
live AI call ran. Deliver the changed-files/full archives, then ask for a desktop
and narrow-width layout retest. If accepted, continue MT-016-F01 before U06.

The next screenshot shows MT-018-F01: candidate location **Prishtina** fails the
required **Prishtina, Kosovo**. The correction adds a bounded city-hierarchy
match only when one side is city-only and the first comma-delimited components
are exactly equal. Unsafe partial names and conflicting full locations still
fail. The user also approved continuing with MT-016-F01. Vacancy extraction now
requires explicit mandatory wording or a required-section context before saving
an AI-proposed must-have skill. Unsupported responsibilities such as **Code
review** are removed from must-haves and surfaced as recruiter-review
ambiguities. Focused matching/extraction tests pass with `42 passed`; the
complete quality gate passes with `603 passed`, including Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI request ran. Package only changed files and request browser checks for
both the filter result and one fresh AI extraction. After acceptance, continue
MT-016-U06. V01 layout acceptance remains pending unless the user explicitly
confirms it.

Immediate next action: complete verification and packaging for MT-018-F01 plus
MT-016-F01. Do not provide the full-project ZIP unless the user requests it or a
major checkpoint/session handoff requires it. Keep the remaining MT-012 checks
recorded. DEMO-002 remains paused for the manual-review pass.

The user confirmed MT-018-F01 and MT-016-F01 and asked for the next task. The
tracker contained 31 Open findings before starting MT-016-U06; proposals and
implemented items awaiting browser retest were counted separately. U06 now adds
an atomic **Confirm and open vacancy** primary action while retaining **Confirm
only**. Both confirmation paths redirect to a focused success summary near the
top of vacancy detail with a state-appropriate **Evaluate candidates** or **Open
vacancy** action. A failed combined lifecycle transition rolls back confirmation.
Focused vacancy-intake coverage passes with `40 passed`; the complete quality
gate passes with `606 passed`, successful Django system, deployment, static,
migration-drift, Ruff, formatting, and dependency checks. No live AI request
ran. Thirty findings remain Open after U06 moves to implemented/browser-retest
pending. V01 layout acceptance remains separately pending.

Immediate next action: deliver the changed-files package and ask the user to
retest both confirmation buttons and the focused landing position. Do not provide
a full-project ZIP unless requested or needed for a major handoff.

The user confirmed MT-016-U06, which also resolves the equivalent MT-017-U01
proposal. The next slice implements MT-018-U01/C01/V01: recruiter-facing
**Eligibility check** wording, **Eligible for scoring** rather than **Passed**, a
prominent no-rule warning with **Review eligibility rules**, and a compact
responsive summary strip. Evaluation and shortlist behavior are unchanged.
Focused filtering coverage passes with `27 passed`; the complete quality gate
passes with `607 passed`, successful Django system, deployment, static,
migration-drift, Ruff, formatting, and dependency checks. No live AI request
ran. Package only this slice's changed files and ask for one no-rule
desktop/narrow browser recording. Twenty-seven findings remain Open after this
slice moves to implemented/browser-retest pending.

Immediate next action: deliver the changed-files package for
MT-018-U01/C01/V01 and wait for browser confirmation. Do not provide a
full-project ZIP unless requested or needed for a major handoff.

The user continued after the MT-018-U01/C01/V01 delivery, confirming that slice.
The next Open task, MT-019-V01, now rounds the recruiter-facing deterministic
score to a whole percentage on both shortlist and assessment review pages.
Skill rows use **Full weight** or **No points** and keep the exact decimal
awarded/possible values inside a closed **Exact calculation** detail. Stored
scores and all ranking behavior are unchanged. Focused shortlist/review coverage
passes with `22 passed`; the complete quality gate passes with `607 passed`,
successful Django system, deployment, static, migration-drift, Ruff,
formatting, and dependency checks. No live AI request ran. Package only this
slice's changed files and request a shortlist browser retest. Twenty-six
findings remain Open.

Immediate next action: deliver the changed-files package for MT-019-V01 and wait
for browser confirmation. Do not provide a full-project ZIP unless requested or
needed for a major handoff.

The user confirmed MT-019-V01 and asked to combine compatible remaining work.
The 26 Open findings are now grouped into six deliveries: MT-020 (5), MT-021
(5), MT-022 (4), MT-023 (5), dashboard/onboarding duplication (6), and the
candidate-list action bar (1). The first batch implements all five Open MT-020
findings. Algorithm v4 adds conservative **Automated testing** aliases for
`pytest`, `automated test suites`, and `test automation`. The shortlist now uses
a compact candidate summary, side-by-side skill/AI signals, Matches/Gaps/Verify
counts and accordions, collapsed score evidence/history, and a primary review
action. Successful assessment generation opens the dedicated review page at a
focused **Assessment ready** summary. Focused taxonomy/shortlist/assessment/
review coverage passes with `86 passed`; the complete quality gate passes with
`614 passed`, successful Django system, deployment, static, migration-drift,
Ruff, formatting, and dependency checks. No live AI request ran. Package only
this combined batch. Twenty-one findings remain Open.

Immediate next action: deliver the changed-files package for the combined
MT-020 batch and wait for browser confirmation. Do not provide a full-project
ZIP unless requested or needed for a major handoff.

The user confirmed the combined MT-020 batch. The combined MT-021 batch now
implements U01/V01/V02/U04/U06 and absorbs compatible U02/U03/C01 proposals.
The assessment detail is one compact decision-focused workspace with expandable
evidence and a sticky/adjacent decision surface. Decision choices are labelled
cards with notes immediately below. A successful save redirects to and focuses
**Decision saved**, showing the immutable current version and either **Generate
outreach draft** after approval or **Back to review queue** after reject/revisit.
The saved current decision replaces the open empty form; **Change decision**
expands the next-version warning and form. History and outreach are secondary
collapsed sections. Focused assessment/decision/outreach coverage passes with
`48 passed`; the full quality gate passes with `616 passed`, successful Django
system/deployment/static/migration checks, Ruff lint/formatting, and dependency
compatibility. No live AI request ran. Sixteen findings remain Open.

Immediate next action: deliver the changed-files-only MT-021 package and ask for
one desktop browser recording covering the initial decision page, an approved
save/landing state, and the collapsed **Change decision** form. After browser
confirmation, continue with the combined MT-022 outreach batch. Do not provide
a full-project ZIP unless requested or needed for a major handoff.

Delivery workflow: provide a ZIP containing only changed files with repository-
relative paths; keep the working project and full project archive updated.
Include changed testing docs, check commands, and explicit Git add/commit
commands with every patch. Warn early when the conversation becomes long and
prepare an updated handoff before switching chats.

Wait for the user's next instruction. Preserve `CR-001`, `CR-003`, `CR-002`, `CR-005`,
`CR-004`, `DEF-001`, the reproducible demo, frozen evaluation, explanation
review, production/deployment, minimized usage reporting, durable jobs, staged
deletion, and separate individually approved candidate-decision and outreach
actions. Resume `DEMO-002` only after the user agrees the manual-review pass is
ready; direct mailbox sending and other proposals still require explicit scope
approval.

The user confirmed the combined MT-021 decision-review batch on 2026-09-20.
The combined MT-022 batch now implements U01/U02/C01/V01 plus the approved first
stage of F01. Saving an approval prepares an outreach email only when the
candidate has an email address and recorded contact permission passes. Missing
email or blocked contact leaves the human decision recorded, creates no unusable
draft, and shows a correction path. The routine draft page is one composer with
exact recipient, editable subject/body, compact contact status, and a primary
**Open in email app** action. Email-app, copy, and export actions repeat
currentness/contact checks and create the exact-version approval and immutable
action record. The `mailto:` handoff records actor/time but neither sends nor
claims delivery. Connected Gmail/Microsoft 365 delivery remains proposed.

Verification: focused decision/outreach/demo/lifecycle coverage passes with
`52 passed`; the complete quality gate passes with `619 passed`, successful
Django system/deployment/static/migration checks, Ruff lint/formatting, and
dependency compatibility. No live AI request ran. Twelve findings remain Open.

Immediate next action: deliver the changed-files-only MT-022 package and ask
for one desktop browser test covering safe approval-to-composer, inline edit,
**Open in email app**, and the blocked/missing-email correction state. After
browser confirmation, continue with the combined MT-023 review-queue batch.
Do not implement connected mailbox sending without explicit scope approval.

The user confirmed the combined MT-022 outreach batch. The combined MT-023
batch now implements U01/U02/V01/C01/C02 and absorbs compatible V02. The review
queue defaults to **Needs attention**, defined as the union of pending decisions,
changed inputs, gaps, uncertainties, profile ambiguities, and deterministic
unknown-fact review flags. The compact summary strip shows attention, pending,
approved, and total. Cards show **Needs attention** as the workflow state and
label the separate signal as **AI assessment: Green/Amber/Red · score/100**.
Saved decision labels are Approved/Rejected/Revisit later, full review guidance
is collapsed, and the bottom notice matches the two-stage email workflow.

Verification: focused review/decision/demo coverage passes with `20 passed`; the
complete quality gate passes with `620 passed`, successful Django system,
deployment, static, migration-drift, Ruff, formatting, and dependency checks.
No live AI request ran. Seven findings remain Open.

Immediate next action: deliver the changed-files-only MT-023 package and ask for
one desktop browser recording of the default queue, summary strip, an approved
item that still needs attention, and **Show review details**. After confirmation,
continue with the combined six-finding dashboard/onboarding duplication batch.

MT-022 received one browser follow-up after the user applied the previously
missing migration. Outlook displayed `+` for spaces in the `mailto:` subject and
body because `urlencode` used form-style encoding. The handoff now uses
percent-style encoding (`%20`) and regression coverage verifies both the raw URL
and exact decoded body. Package this as a small hotfix before continuing.

The user confirmed MT-023 and the Outlook encoding hotfix. The combined six-
finding dashboard/onboarding batch now implements MT-002-V01/V02/V03,
MT-037-U01/C01, and MT-043-V01, while absorbing MT-002-C01. Both roles see direct
**Add candidates** and **Create vacancy** actions. The heading badge is the only
role indicator. Administrators are explicitly told they can perform recruiter
work; teammate, client, and organization settings are optional, authorized
actions with compact labels. Focused dashboard coverage passes with `20 passed`.

The user requested a lower-output validation workflow to avoid chat limits. For
small fixes and UI batches, run only directly relevant tests plus concise static
checks, give the user `uv run python scripts/check.py`, and wait for their result.
Reserve the complete suite in this environment for major releases or explicit
requests.

The user confirmed the dashboard/onboarding batch. MT-003-V02, the final Open
manual-review finding, was implemented and then confirmed by the user on
2026-09-21: **Create candidates from CVs** is the only primary Candidates-page
action, while quick add, CSV import, intake history, and pending extraction are
grouped under **More actions**. The tracker has zero Open findings; proposals
remain outside the approved manual-review fix scope. The approved manual-review
pass is complete.

Verification for the final action-bar batch passes with `43 passed` across
candidate intake, unified intake, and background jobs. Migration drift and
focused Ruff lint/format checks pass. The user will run the complete quality
gate locally with `uv run python scripts/check.py`.

After closing the manual-review pass, the user approved recording a narrower
product direction before further implementation. `DIR-001` adds
`docs/product_direction_plan.md` and synchronizes the roadmap, specification,
architecture, state, and handoff. Candidate Matcher is positioned as an AI
shortlist engine and recruiter review workspace rather than a full ATS. The
planned sequence covers vacancy-centric intake, reusable organization candidates,
deliberate candidate-pool reuse, a central ranked shortlist, exception-focused
review, simplified safeguarded outreach, optional organization BYOK with
platform fallback, privacy hardening, and hosted-SaaS onboarding. This checkpoint
changes documentation only. `FLOW-001` was subsequently finalized for
implementation on 2026-09-22.

`DIR-002` extends that canonical plan without changing the implementation order.
The UI should assume recruiters want minimal administration: AI/background work
handles repetitive extraction, comparison, ranking, evidence linking, and
exception detection; recruiters provide inputs, inspect exceptions, and make
final decisions. The planned client-readiness tasks are `ACCESS-001` (block
platform-owner accounts from membership in real client tenants), `RET-001` (build
on existing staged retention with a 24-month meaningful-activity default,
optional 12 months, and 30-day warning), and `LEGAL-001` (prepare onboarding and
data-processing agreement inputs for qualified legal review). No application
code changed in this documentation checkpoint.

`OUT-003` was implemented on 2026-09-26 without a migration. Optional email
preparation now supports approved outreach, a neutral revisit/status update
with an optional follow-up date, and respectful rejection. Recruiter-provided
candidate-facing guidance is separate; internal decision notes and AI scoring
details never enter the generation prompt. Existing currentness, contact-
permission, editable-version, exact-draft approval, audit, and no-auto-send
boundaries remain. Focused verification passes with `43 passed`. Browser
confirmation is next; after approval, continue with `ACCESS-001`.

On 2026-09-27 the user reported that vacancy/candidate edits did not update the
shortlist. The correction refreshes an open vacancy immediately after a revised
requirements version is confirmed, and refreshes every linked open vacancy when
the candidate's matching-relevant location changes. Display-only name/contact,
vacancy-title, and client edits intentionally do not append redundant runs. No
migration was added.

On 2026-10-02 the first browser review of the simplified vacancy page showed an
overlong, poorly balanced layout. A visual-only refinement groups the essential
fields into Role, Skills, and Work requirements, compacts eligibility controls,
uses a two-column optional-details grid, hides the empty saved-rules state, and
places the original vacancy in a collapsed scroll-bounded preview. The approved
Analyze → Review → Save and add candidates flow remains unchanged.

On 2026-10-03 pasted and uploaded copies of the same consulting-program vacancy
exposed nondeterministic AI classification: English, training-day availability,
and motivation could appear as must-have skills. The prompt now defines skills
more narrowly, and server-side normalization routes recognized languages to
language requirements and general availability/motivation/eligibility phrases
to notes-only Other requirements. The guard resolves shortened provider labels
against their complete source sentence, preventing **Consulting profession**
from escaping the motivation rule. Regression coverage feeds three provider-
output variants into the same source and verifies identical persisted categories.

The next pasted/uploaded recordings showed broader drift: curriculum topics
appeared as pasted-only nice-to-have skills, the programme's awarded MCPC
credential appeared as an applicant certification, and education, summary, and
ambiguities differed. Policy v4 now applies section-aware normalization and
stores one organization-scoped fingerprinted extraction snapshot on the
requirements version. An explicit title line in source text is canonical, so an
uploaded copy called **test** and a pasted copy share the same normalized source
fingerprint and snapshot. Reuse never crosses tenants or policy versions.
Policy v4 also drops non-actionable programme-role/seniority warnings, drops a
missing-years warning when no prior experience is explicitly required, and
removes duplicate skill ambiguities for phrases routed to Other requirements.
Empty Other/unknown role and unknown seniority controls are omitted from routine
review. Migration `vacancies.0005` adds the three snapshot metadata fields.

On 2026-10-04 the compact **Review vacancy** page began reusing the full draft
page's shared Eligibility rules editor. It supports inline custom-rule creation
and editable saved-rule rows; Edit/Delete actions and their cancel/completion
paths return to `#eligibility-rules` on review. The add action saves current
review values, structured eligibility selections, and the custom rule in one
transaction. No migration was added.

The 2026-10-04 vacancy-intake privacy follow-up keeps missing-policy setup inside
**Add candidate CVs**. Organization administrators can select and save the
approved applicant-storage reason inline; ordinary recruiters see a nonblocking
administrator notice. **Advanced settings** passes a same-host return target to
the full retention page, whose policy save returns to candidate upload. Tenant
authorization and outreach blocking for an unconfigured reason are unchanged;
no migration was added.

The 2026-10-04 vacancy-intake presentation follow-up moves the compact
application context below candidate cards and directly before the final action,
making identity review the page's primary task. Its text is contained in a
bordered summary. **Select all ready** now toggles to **Clear selection**. The
vacancy path omits the advanced CSV mapper (generic bulk intake still has it),
and the repeat-upload button now says **Add CVs** beneath the **Add more CVs**
disclosure. No migration was added.

On 2026-10-05 a profile-confirmation HTTP 500 was traced to automatic shortlist
refresh for a vacancy with no skill requirements. Such an entry correctly has a
zero score and empty `score_breakdown`, but Django model validation rejected the
empty JSON list. `ShortlistEntry.score_breakdown` now permits blank values and
migration `matching.0009` records the state change. Vacancy-scoped batch profile
confirmation and shortlist refresh now share one transaction. Regression tests
cover both the intake route and direct automatic refresh; the focused set passes
with `3 passed`, Ruff and Django checks pass, migration drift is clean, and the
complete suite was not run at the user's request.

On 2026-10-07 the generic **Add candidate CVs** vacancy dropdown was found empty
because the emergency profile-confirmation ZIP had overwritten the latest
unified intake view with an older copy. Since `CandidateIntakeBatchForm` safely
uses an empty vacancy queryset until an organization is provided, this removed
all choices. The cumulative correction restores the latest unified and inline
processing view, passes `organization=organization`, and retains the atomic
profile-confirmation/shortlist fix. A focused route test now asserts that the
tenant's open confirmed vacancy is shown and a different tenant's vacancy is
not. No migration was added.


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
