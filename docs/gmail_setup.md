# MT-074 — Organization Gmail accounts and individual sending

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

The durable database claim is unique per decision, across draft revisions. It is
committed before provider I/O; repeated submits and concurrent claims cannot send
the same decision again. Gmail calls are not automatically retried or replayed
after authentication/transport errors. This initial milestone deliberately offers
no resend/retry action, including for rejected/pre-send failures. Do not create
a new decision merely to bypass a blocked send. Reconciliation and safe retry of
known failures belong to the next email follow-up task.

Statuses:

| Status | Meaning |
| --- | --- |
| Sending / outcome not yet confirmed | Claim exists; request running or process interrupted. Duplicate sends blocked. |
| Sent · accepted by Gmail | Gmail returned a message identifier. Inbox delivery/read receipt is not confirmed. |
| Failed · not accepted | Pre-send check/authorization failed, or Gmail explicitly rejected the request. |
| Outcome unknown | Transport/server/unexpected failure may have followed acceptance. Check Gmail Sent before any follow-up. |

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
9. A failed/unknown attempt is visible and cannot be retried automatically.

Automated provider-free tests cover these boundaries, token encryption and renewal,
state replay/expiry, OAuth identity/refresh requirements, MIME content and safe
outcomes. Live persistent consent, refresh and recipient delivery remain user-run.

Official references:
- https://developers.google.com/identity/protocols/oauth2/web-server
- https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send
- https://support.google.com/cloud/answer/15549945
