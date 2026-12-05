# Pre-release Change Review

This file records product changes discussed after `DEMO-001`. Items remain
outside the roadmap until their status is **Approved for implementation**.

Status values: **Approved direction**, **Approved for implementation**,
**Proposed**, **Deferred**, and **Rejected**.

## CR-006 — Candidate correction and conflict-safe profile confirmation

Status: **Implemented — browser retest pending, 2026-08-29**

The page-by-page manual review found that recruiter-supplied candidate location
could conflict with a CV-derived profile while individual and batch confirmation
still treated the draft as clean. It also found no normal-app path to correct
candidate/source assertions or remove a questionable extracted skill.

- Active organization members can correct candidate identity/contact fields;
  tenant-local email/phone duplicates are checked again before saving.
- Candidate source/privacy assertions can be updated with the approved plain
  wording. Source references are checked against other candidates before saving.
- Candidate and source edits create minimized immutable audit events containing
  only organization, actor, object type/ID, action, and time.
- Profile correction never mutates an existing snapshot. It creates a new
  numbered draft tied to the same unchanged CV, permits supported skills to be
  removed, and reruns deterministic evidence checks.
- A non-blank candidate location that conflicts with the CV profile location is
  an explicit exception. Individual confirmation fails and batch review excludes
  the draft until the trusted record or supported profile is corrected.
- The candidate page shows email, phone, and location and presents source/privacy
  data as responsive cards rather than a page-widening table.

No AI request, prompt, raw response, automatic decision, or outreach action was
added. The only schema change extends minimized audit-event choices/constraints.

## CR-001 — Managed multi-organization SaaS

Status: **Complete — 2026-08-27**

For our app, the agreed middle ground is:

- Platform owners create organizations and their first administrator.
- Organization administrators create and manage their recruiters.
- Users belonging to multiple organizations can switch workspaces.
- Candidate data remains strictly separated by organization.
- Client companies remain internal customers within an organization.
- Django admin remains technical-only.
- There is no public signup or billing yet.

This is a managed multi-organization SaaS. The existing organization and
membership architecture already supports much of the isolation model; the
missing part is a safe in-application management interface.

Important boundaries:

- A platform owner manages organization lifecycle and administrators but does
  not automatically gain access to candidate content inside every organization.
- Organization administrators can manage only memberships in their own
  organization.
- Django superusers remain technical operator accounts, not customer accounts.
- Organization creation, membership changes, suspension, and deletion must be
  audited without copying private candidate content.

Implementation note: `accounts.User.is_platform_owner` is an explicit capability
separate from Django staff/superuser state and organization membership. Platform
owners have an application-owned organization list, atomically provision a tenant
with its first administrator, manage administrator memberships, and use the staged
organization suspension/recovery workflow without receiving tenant content access.
Organization administrators manage recruiter memberships only under
**Organization settings → Team members**. New accounts require a temporary
password; existing usernames are linked without changing their password or global
account state. A signed-in account can replace its temporary password through the
normal account-security page. Removing a membership removes only that workspace access. Users
with several active memberships receive an explicit workspace switcher. Immutable
content-free tenant-management events retain only numeric organization/user IDs,
role, actor, action, and time. Public signup, invitations/email delivery, billing,
and automatic platform-owner access to recruitment records remain unavailable.

## CR-002 — Dependency-aware data lifecycle and storage control

Status: **Complete — 2026-08-25**

Problem: immutable profiles, shortlist runs, assessments, decisions, outreach
versions, usage events, background jobs, and private documents can accumulate.
Deleting rows individually could break evidence and approval history.

Recommended solution: add an organization-level retention policy and delete
complete dependency bundles only when they are no longer operationally or
legally required.

### Retention groups

1. **Temporary intake data**
   - Automatically remove abandoned pending intake files and extracted text
     after a short configurable period; suggested default: 7 days.
2. **Operational job history**
   - Remove completed background jobs/tasks after a configurable period;
     suggested default: 90 days. Keep only minimized aggregate counts if useful.
3. **Uncommitted workflow history**
   - Purge an obsolete shortlist bundle only when it is not current, is older
     than the policy limit, and has no recruiter decision or outreach record;
     suggested default: 180 days.
   - Purge a complete abandoned outreach version chain only when no version was
     finally approved, copied, or exported and the chain is older than the
     policy limit. Do not delete one parent version from the middle of a chain.
4. **Decision-bearing recruitment history**
   - Assessments, decisions, approved outreach, and action history remain linked
     and inspectable while their candidate/workspace retention period is active.
   - Candidate purge already removes private CVs, profiles, shortlist entries,
     assessments, decisions, and outreach through the dependency chain, while
     retaining only a minimized candidate tombstone and audit event.
5. **Usage and audit metadata**
   - Keep only the already minimized metadata for a configurable period;
     suggested default: 12 months unless contractual/legal needs require longer.
   - Never preserve prompts, responses, CV text, decision notes, or outreach
     bodies merely for reporting after their owning workflow is purged.
6. **Organization deletion**
   - Platform owner or organization administrator requests deletion; access is
     suspended immediately and a suggested 30-day recovery window begins.
   - A scheduled service then deletes the complete organization dependency tree
     and private files, retaining only a content-free organization tombstone.
   - Encrypted backups expire through their normal documented rotation; they are
     not treated as a live searchable archive.

### Safety and administration

- Current candidate/workflow records are never removed only because they are
  old; the applicable organization retention policy and dependency checks must
  authorize deletion.
- Legal hold or explicit retention exceptions block scheduled deletion.
- Organization administrators receive a retention dashboard with counts,
  estimated affected records, dry-run preview, exceptions, and explicit
  confirmation. It must not expose data from another organization.
- The scheduled cleanup process uses application services, transactions, and
  private-file verification; it does not require customer Django-superuser
  access.
- Every purge records a minimized audit event with organization/object IDs,
  actor or system marker, policy version, and timestamp.

### Suggested implementation order

1. Add read-only storage/retention counts and a dependency-aware dry-run report.
2. Add organization retention settings and administrator controls.
3. Add scheduled cleanup for temporary data, completed jobs, and safe obsolete
   workflow bundles.
4. Add staged whole-organization suspension, recovery, and purge.

Implementation note: organization administrators now have an application
retention dashboard with versioned limits, dry-run bundle counts, estimated
temporary private bytes, legal hold, scoped exceptions, and exact confirmation.
The daily lifecycle service minimizes abandoned intake payloads, deletes expired
completed jobs, removes only obsolete shortlists with no decision/outreach, and
removes only complete outreach chains with no final approval/copy/export. Current
runs and decision-bearing history remain protected. Organization deletion now
suspends access immediately, supports administrator recovery during the policy
window, and is completed by a separate scheduled whole-tenant purge with private-
file deletion verification. Content-free lifecycle events and an organization
tombstone survive the tenant purge. Existing candidate-level expiry continues to
use its separate staged individual-review command.

## CR-003 — In-app client-company management

Status: **Complete — 2026-08-25**

- Client companies remain optional organization-owned records used by agencies
  to identify the hiring customer for a vacancy. They are not tenants, candidate
  owners, or login accounts.
- Organization creation does not require a client company; direct employers can
  leave the relationship empty.
- Organization administrators manage client companies under **Organization
  settings → Client companies**.
- Recruiters select an active client company while creating or editing a vacancy.
  The vacancy form provides administrators a convenient add-client shortcut.
- Deactivation prevents selection for new vacancies but preserves historical
  vacancy relationships.

Implementation note: organization administrators now have an application-owned
**Organization settings → Client companies** list with create, edit,
deactivate, and reactivate actions. Slugs are generated as stable internal
identifiers. Recruiters can select only active same-organization clients on new
vacancies and can edit a vacancy's title/client without rewriting its original
description or immutable requirements snapshots. An inactive client remains
available only to retain the exact vacancy already linked to it; it cannot be
newly assigned. Administrator vacancy forms include a safe return-and-select
add-client shortcut. Direct-employer vacancies remain client-free, client
records create no workspace or account, and no model or migration changed.

## CR-004 — Unified candidate intake and batch profile confirmation

Status: **Complete — 2026-08-24**

Candidate creation should be CV-first and exception-focused. Manual entry and
CSV migration remain available, but recruiters should not repeatedly type data
that can be safely proposed from a CV or attach every CV in a separate later
step.

### Intake flows

- Make **Create candidates from CVs** the primary candidate-creation action.
- A single-CV upload proposes identity fields in an editable review screen and
  creates the candidate, source record, and CV together after confirmation.
- Multi-CV upload reuses shared source and compliance information, detects
  likely duplicates, and presents invalid, ambiguous, or conflicting records
  as exceptions.
- CSV intake can accept corresponding CV files in the same workflow. Matching
  must use an explicit `cv_filename` or stable external identifier. The system
  must never guess using a fuzzy name match; missing, duplicate, and conflicting
  mappings remain unresolved for recruiter review.
- Manual creation becomes a lightweight quick-add flow requiring only the
  minimum identity/contact information. A CV can be included in the same action
  or added later.
- Candidate provenance, lawful basis, consent, and contact permission remain
  recruiter-supplied or explicitly selected; AI must not infer them.

### Batch profile confirmation

- After evidence validation, recruiters may select **Confirm all eligible
  profiles** without opening every clean profile individually.
- Batch-eligible profiles must have no unsupported evidence, validation error,
  duplicate conflict, unresolved identity field, or other review exception.
- Exception profiles are excluded from the batch action and require individual
  review. The review screen must clearly show included and excluded counts and
  allow any profile to be opened before confirmation.
- The batch action creates an individual confirmed profile/version and approval
  record for every included candidate, recording the actor, timestamp, and
  validated draft version. Every result remains individually inspectable and
  reusable after confirmation.
- Batch confirmation is an explicit recruiter action, not automatic AI
  approval. It confirms extracted candidate information only; final candidate
  decisions remain individually inspectable and approved, and outreach remains
  a separate approved action.

### Later intake options

- Vacancy-specific application forms or email inboxes may create candidate
  intake records automatically, while retaining the same duplicate, provenance,
  consent, evidence, and review controls.

Implementation note: **Create candidates from CVs** is now the primary candidate
action and reuses the reviewed intake batch for one or several CVs. The same
screen accepts exact `cv_filename` CSV mappings without fuzzy name matching.
Quick-add accepts an optional CV in the same transaction. Each accepted intake
item retains a safe exact link to its accepted private CV after temporary data is
cleared. The intake profile-review page derives included/excluded rows from that
link and confirms only grounded drafts with no ambiguities, sensitive-content
flag, stale source, or candidate-state exception. Existing profile confirmation
actor/time fields remain the individual approval record; candidate decisions and
outreach are unchanged and separate.

## CR-005 — Practical candidate privacy and source fields

Status: **Complete — 2026-08-25**

Recruiter-facing candidate intake should use plain language and safe practical
defaults while retaining the underlying privacy, provenance, and outreach
controls. Where possible, these are presentation and workflow changes rather
than unnecessary internal field renames or schema redesign.

### Recruiter-facing wording

- **Reason for storing data** replaces the displayed label **Lawful basis**.
  Helper text explains that this is the permitted reason for processing the
  candidate record, with clear organization-approved choices.
- **Consent** replaces **Consent status**. Its default is **Not recorded**;
  consent must never default to **Given**.
- **Allowed contact** replaces **Contact permission**, using understandable
  choices such as **Application only**, **Future roles allowed**, **Do not
  contact**, and **Not confirmed**.
- **Delete or review on** replaces **Retention until**. The date is calculated
  automatically from the organization's retention policy when possible, while
  authorized users can review documented exceptions.
- **Source name** is displayed with the helper text: **Where this candidate
  record came from.**
- **Source reference** is displayed with the helper text: **Optional stable ID
  or reference from the original source.**

### Practical workflow rules

- Direct applications, recruiter sourcing, referrals, imports, and other
  organization-approved intake methods expose only the relevant reason and
  contact choices.
- Bulk workflows can apply shared source and privacy values once, while source
  references remain record-specific where supplied.
- Source references support traceability and deterministic duplicate/import
  matching but are optional and must not be used as a fuzzy identity guess.
- Consent and allowed contact remain separate concepts. Outreach cannot be
  approved when the reason for storing data is missing or allowed contact does
  not permit it. When consent is the selected processing reason, valid recorded
  consent is also required.
- The interface provides concise explanations and validation messages so normal
  recruiters can complete intake without interpreting legal terminology.

Implementation note: the stable database values remain unchanged while all
recruiter intake, candidate-source review, and outreach surfaces translate them
into the approved plain language. **Future roles allowed** is the only state that
permits rediscovery outreach; **Application only**, **Do not contact**, and **Not
confirmed** remain safe blockers. Final approval also requires a recorded reason
for every source and, when that reason is consent, consent recorded as **Given**.
Candidate/source/document dates remain explicit delete-or-review dates rather
than receiving an invented universal default. CR-002 separately supplies
organization policy limits for abandoned intake, jobs, uncommitted workflow
history, minimized metadata, and staged organization deletion.

## DEF-001 — Canonical skill matching

Status: **Complete — 2026-08-24**

Problem: deterministic shortlist generation can reject a valid match when the
confirmed candidate profile and vacancy express the same skill differently,
for example candidate skill **Python** versus vacancy skill **Python
development**. A later AI assessment may understand the relationship, but it
must not be required to repair an incorrect deterministic shortlist result.

### Required correction

- Canonicalize skill terms produced by both candidate-profile and vacancy
  extraction, while preserving the original source wording and evidence.
- Apply the same canonicalization again when comparing saved profile and
  vacancy versions so existing confirmed records benefit without mandatory
  re-extraction.
- Use controlled, reviewable aliases for safe equivalences such as **Python
  development**, **Python programming**, and role wording that clearly denotes
  the canonical skill **Python**.
- Do not use unrestricted substring matching; terms such as **Java** and
  **JavaScript** must remain distinct.
- Use canonical skills consistently for must-have checks, deterministic scores,
  and shortlist inclusion, while displaying the original evidence to the
  recruiter.
- Terms that remain unresolved after deterministic normalization may receive an
  explainable AI semantic-match suggestion. AI must not silently create an
  alias, mutate confirmed data, or override a hard constraint.
- Add focused tests for equivalent phrases, case and punctuation variation,
  unsafe near-matches, saved-version matching, and unresolved-term behavior.

Implementation note: the first controlled policy covers explicit Python and
Django developer/development wording. Unknown terms remain separate. No AI
fallback was required for this deterministic correction; unresolved semantic
suggestions remain optional future work and cannot override a hard constraint.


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
