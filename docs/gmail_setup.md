# Organization Gmail accounts and individual sending (MT-074/075)

The user confirmed MT-072/073 Gmail authorization and self-email receipt, then
approved persistent organization accounts plus explicit sending of one reviewed
candidate draft. Bulk sending and personal sender selection remain later work.

## Apply and configure locally

Apply the changed-files patch on top of MT-073. Use the same Google Web OAuth
client and Gmail API project. Add this **additional** authorized redirect URI:

```text
http://127.0.0.1:8000/integrations/gmail/account/callback/
```

Keep the existing self-test callback if you still use it. Add these new settings
to the ignored local `.env`; copy the actual existing client values, not names
of the test variables:

```dotenv
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=your-client-id.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=your-client-secret
GMAIL_REDIRECT_URI=http://127.0.0.1:8000/integrations/gmail/account/callback/
GMAIL_TOKEN_ENCRYPTION_KEY=your-generated-key
```

Generate the encryption key on your computer, then copy it into `.env`:

```powershell
uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep the key stable and backed up securely alongside deployment secrets. Do not
commit or share it. Losing/changing it makes stored connections unreadable;
reconnect each organization after restoring a working configuration. This key
is separate from Django SECRET_KEY. Google credentials remain platform settings;
organizations do not configure Google Cloud or upload credentials files.

Run from the project root:

```powershell
uv sync --extra dev
uv run python manage.py migrate
uv run python scripts/check.py
uv run python manage.py runserver
```

The existing transient test connection is not imported. An administrator must
explicitly authorize the persistent organization mailbox once. Optional:
`GMAIL_TEST_ENABLED=false` hides the old temporary test screen.

## Administrator flow

Open Account menu > Email accounts, or:

```text
http://127.0.0.1:8000/organizations/bara-bar/email-accounts/
```

Only active organization administrators may connect/change/disconnect the sender.
One shared mailbox belongs to each organization. The connection screen clearly
states that all active recruiters in that organization may use it; per-recruiter
sender grants and personal accounts are not implemented in this milestone.
Click Connect Gmail, choose your Google-approved test account and allow sending
and email-address identity permissions. No inbox reading is requested. A refresh
token is encrypted in the database, allowing automatic access-token renewal
between sessions. During Google's External/Testing phase, Google normally expires
these authorizations/refresh tokens after seven days; reconnect when required.
Production/public use requires the appropriate Google verification/deployment
configuration and an HTTPS callback. There is no new background worker workflow.

Reconnect/change retains previous send records and invalidates old preview
confirmations. Failed/rejected/cancelled OAuth leaves an existing mailbox intact.
Disconnect erases the stored token, invalidates outstanding previews/OAuth state,
and blocks further sends; requests already handed to Google cannot be recalled.
It does not revoke the Google grant remotely; remove access through Google
Account > Security if required. Suspended organizations cannot use the account.

## Recruiter flow and first live test

Use a candidate whose recorded address you control. Open a current saved email
from vacancy emails or Reviews, then **Review and send with Gmail**. The separate
confirmation page displays the connected sender, recorded recipient and exact
saved subject/body. **Approve and send email** is the only send action. GET,
connecting Gmail, preparing drafts, editing and decisions never send anything.
Unsaved composer edits disable external-action buttons until saved as a new
immutable draft. A signed ten-minute confirmation binds actor, tenant, draft,
content, recipient and mailbox generation. The server rechecks latest draft,
latest/current decision, candidate/vacancy eligibility, membership and source/
contact permission at claim and again after token refresh immediately before I/O.
The explicit send also records approval of that exact draft version.

Each attempt has a unique sequence number within its decision, across draft
revisions. The claim is committed before provider I/O. Preview confirmations bind
the previous attempt, preventing repeated/concurrent POSTs from silently making
another attempt. Only a fresh preview and explicit **Approve and retry email**
can retry a failure confirmed not accepted. Accepted and unconfirmed outcomes
remain blocked. Gmail calls are never automatically retried or replayed.

## Safe retry and Gmail checks (MT-075)

After a confirmed pre-send authorization/currentness/account failure, or a
recognized Gmail rejection (HTTP 400/401/403/404/429), fix the cause and reload the
send page. If the current draft/decision/contact/membership/account checks pass,
review the current saved message and explicitly approve a retry. Every attempt
retains its own draft, actor, sender, recipient and original outcome. A sending
limit rejection has a server-enforced one-minute minimum wait; the actual quota
may require longer. HTTP 408, network failures, 5xx responses and malformed
success responses remain unconfirmed and cannot be retried through this UI.
Old generic `provider_rejected` failures from MT-074 lack an exact status and
remain blocked conservatively. Known old pre-send failures can be retried.

For an unknown result, check the sender's Gmail Sent folder. **Found matching
message in Sent** records a manual sent confirmation with actor/time/evidence.
**Checked — still unconfirmed** records a check but never unlocks resend. If a
message appears later, add a found-message confirmation. Notes are internal and
never copied to a candidate email or AI prompt. Repeated/stale resolution POSTs
are rejected. An unresolved processing claim exposes these actions only after
ten minutes; this never cancels or retries an in-flight send. No new inbox-read
scope is requested, and the application does not inspect Sent automatically.

Failure and resolution errors appear in the send/check section and receive focus.
History is collapsed below the message and includes original provider outcomes,
all numbered attempts, original saved versions and immutable human observations.
No decision should be recreated merely to bypass a blocked send.

Statuses:

| Status | Meaning |
| --- | --- |
| Sending / outcome not yet confirmed | Claim exists; request running or process interrupted. Duplicate sends blocked. |
| Sent · accepted by Gmail | Gmail returned a message identifier. Inbox delivery/read receipt is not confirmed. |
| Failed · not accepted | Pre-send check/authorization failed, or Gmail explicitly rejected the request. |
| Outcome unknown | Transport/server/unexpected failure may have followed acceptance. Check Gmail Sent before any follow-up. |
| Sent · confirmed by recruiter | A recruiter found the matching message in Sent; the original provider outcome is retained. |
| Unconfirmed · checked in Gmail | A recruiter checked but could not confirm acceptance. Resend stays blocked. |

The draft has a direct send-record link. Vacancy email rows show Gmail status.
After editing a previously sent draft, the record still displays the original
sent version. Existing email-app/copy/export fallback remains; previous manual
handoffs show a warning to check whether a message was already sent externally.
Replies arrive in Gmail. Inbox synchronization, delivery/bounce webhooks, bulk
sending, attachments and automatic follow-up are not implemented.

## Operations and privacy

OAuth state is user/session/tenant-bound, single use, ten-minute and PKCE protected.
Mailbox generation prevents stale concurrent authorizations overwriting a changed
or disconnected sender. Only the trusted Google endpoints are used. Refresh
credentials are authenticated-encrypted using Fernet; secrets/token bodies are
not rendered or logged. Do not enable DEBUG logging on OAuth/HTTP libraries in
production. Account audit contains only actor/action/time. Delivery retains the
exact immutable draft reference, actor, sender/recipient snapshot, status,
provider identifier and fixed failure code. Terminal outcomes and snapshot fields
cannot be rewritten through model saves. Candidate deletion cascades through
existing draft deletion to send records; organization purge removes mailbox,
authorization and account events. Existing final-approval retention protections
also cover sent drafts. No raw provider response is retained. A crash after
provider acceptance and before local update intentionally leaves an unresolved
claim; there is no exactly-once delivery promise across that network boundary.

## Manual acceptance

1. Admin connects Gmail; reconnect refreshes the organization connection.
2. Recruiter can use sender but receives 403 on account-management POSTs.
3. Preview does not send. Explicit confirmation delivers to the controlled address.
4. Refresh/repeat POST and edited draft cannot duplicate that decision's attempt.
5. Confirm Gmail Sent and displayed actor/recipient/draft/status.
6. Changed recipient/decision/profile/requirements or withdrawn permission blocks use.
7. Another organization cannot inspect account, draft or send record.
8. Disconnect/revocation blocks future sends; retained records stay inspectable.
9. Confirmed failures offer a fresh explicit retry; unknown/accepted outcomes never do.
10. A found-message check is recorded separately without rewriting the provider result.
11. A not-found check remains unconfirmed and never enables resend.
12. Old attempts and earlier message versions remain inspectable after a retry.

Automated provider-free tests cover these boundaries, token encryption and renewal,
state replay/expiry, OAuth identity/refresh requirements, MIME content and safe
outcomes. Live persistent consent, refresh and recipient delivery remain user-run.

Official references:
- https://developers.google.com/identity/protocols/oauth2/web-server
- https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send
- https://support.google.com/cloud/answer/15549945

Official Gmail error guidance: https://developers.google.com/workspace/gmail/api/guides/handle-errors
