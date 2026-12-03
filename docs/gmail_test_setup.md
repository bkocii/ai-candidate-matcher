# MT-072 — Local Gmail connection test

This explicitly approved first integration step connects Gmail in one signed-in
browser session and sends a fixed test message only to Google's verified account
email. Candidate drafts, bulk sending, shared mailboxes, sender selection,
persistent refresh tokens and production integration are not part of this step.

## Configure on Windows

Keep the downloaded Google Web application credentials JSON outside the repository.
Open it locally and copy `web.client_id` and `web.client_secret` into the ignored
project `.env` (do not share the JSON or values):

```dotenv
GMAIL_TEST_ENABLED=true
GMAIL_TEST_CLIENT_ID=your-client-id.apps.googleusercontent.com
GMAIL_TEST_CLIENT_SECRET=your-client-secret
GMAIL_TEST_REDIRECT_URI=http://127.0.0.1:8000/integrations/gmail/callback/
```

In Google Cloud > Google Auth Platform > Clients > your Web client, add exactly
this Authorized redirect URI, including the trailing slash:

```text
http://127.0.0.1:8000/integrations/gmail/callback/
```

Leave JavaScript origins empty. Enable Gmail API in the same project, keep the
External app in Testing, and add your Gmail address under Audience > Test users.
Data Access needs `https://www.googleapis.com/auth/gmail.send`, plus basic
`openid` and `https://www.googleapis.com/auth/userinfo.email` for identifying the
verified sender/recipient. No mailbox-read permission is requested.

Run from project root:

```powershell
uv sync --extra dev
uv run python scripts/check.py
uv run python manage.py runserver
```

Visit with the same host used in the redirect URI:

```text
http://127.0.0.1:8000/organizations/bara-bar/emails/gmail-test/
```

Sign in to Candidate Matcher first. Connect Gmail, choose the Google test account,
and allow the listed permissions. Back in Candidate Matcher verify the displayed
address and fixed message, then click **Send this test email to myself**. Check
Gmail's inbox and Sent folder. Google acceptance is not delivery confirmation.
No worker is needed. Connecting alone never sends email.

The test is unavailable unless explicitly enabled, and always unavailable in
production. The access token is encrypted with a purpose-separated key derived
from Django SECRET_KEY and stored in the server-side session for at most one hour.
Refresh tokens are not stored; reconnect after expiration. Disconnect clears local
connection state; revoke the Google authorization through Google Account > Security
if needed. Existing server sessions expire normally. Only the default database session backend is accepted. Do not share callback URLs containing authorization codes,
credentials, tokens or local debug logs. No provider error body is displayed/logged
by this integration. State is session/user/tenant-bound, ten-minute, one-use; PKCE
protects code exchange. POST actions require CSRF. Used send actions are consumed
before provider I/O and never automatically retried after ambiguous outcomes.
This is a local single-browser smoke test, not a concurrent production sending queue.

## Verification

Provider-free tests cover production/disabled gating, state replay/mismatch,
identity verification flow, token encryption, fixed self recipient, repeated POST,
ambiguous failure and disconnect. Live Google authorization and inbox verification
must be completed locally with the user's private credentials.

Official references:
- https://developers.google.com/identity/protocols/oauth2/web-server
- https://developers.google.com/workspace/gmail/api/auth/scopes
- https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send

## Connection troubleshooting (MT-073)

If connection fails, report only the displayed Diagnostic category. Never copy
the callback URL, credentials or provider response. `invalid_client` means check
client ID/secret pairing and restart Django; `invalid_grant` means start a fresh
authorization and check local clock/redirect if repeated; `token_scope_changed`
means Google returned a different set of permissions; `google_identity_403`
identifies the verified-email lookup. Unexpected categories identify the stage
without exposing the underlying exception. Root cause needs the live category.
