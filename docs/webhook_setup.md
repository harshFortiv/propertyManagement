# Webhook setup

## Required environment variables

Set the variables documented in `channel_integrations.md` in the deployed backend environment. Values must come from the platform application settings. Never commit tokens or app secrets.

## Public endpoints

| Platform | Verification | Ingestion |
|---|---|---|
| Instagram | `GET /api/webhooks/instagram` | `POST /api/webhooks/instagram` |
| WhatsApp | `GET /api/webhooks/whatsapp` | `POST /api/webhooks/whatsapp` |
| Facebook | `GET /api/webhooks/facebook` | `POST /api/webhooks/facebook` |

Configure the platform callback URL as `https://<host>/api/webhooks/<platform>`.

## Verification

The platform sends `hub.mode`, `hub.verify_token`, and `hub.challenge`. The backend compares the token with the corresponding `*_VERIFY_TOKEN` environment variable and returns the challenge as plain text.

If a verification token or app secret is not configured, the endpoint returns a configuration error rather than accepting an unverified request.

## Signature validation

POST requests must contain `X-Hub-Signature-256: sha256=<hex digest>`. The backend verifies the raw request bytes using HMAC SHA-256 and the corresponding app secret. Invalid signatures return HTTP 403.

## Payload validation and retries

The backend validates the platform object and supported event shape. Invalid payloads return HTTP 422. Integration fetch failures and missing credentials return HTTP 503, allowing the platform to retry.

Duplicate `(source_channel, external_lead_id)` events return HTTP 200 with a duplicate count. This makes webhook processing idempotent. A platform retry does not create another lead.

The backend logs processing failures and does not silently pretend that a lead was received.

## Platform configuration

### Meta Instagram and Facebook

1. Create/configure the Meta app and subscribe the app to the required Instagram or Facebook Lead Ads webhook fields.
2. Configure the callback URL and verification token.
3. Set the app secret and access token environment variables.
4. Confirm the app permissions and page/account subscriptions in Meta.
5. Send a test event and verify that the external lead ID is stored.

For Instagram Lead Ads, the webhook `leadgen_id` is retrieved with the official Graph API. For Instagram messaging, supported incoming message events are mapped from the signed webhook payload.

### WhatsApp Business Cloud API

1. Configure the WhatsApp webhook callback URL and verification token.
2. Subscribe to the required message fields.
3. Set `WHATSAPP_APP_SECRET` and `WHATSAPP_VERIFY_TOKEN`.
4. Set `WHATSAPP_ACCESS_TOKEN` for official Cloud API operations.
5. Send a test message and verify the message ID is stored.

## Local testing

Use the test suite to verify HMAC signatures and payload mapping:

```bash
.venv/Scripts/python.exe -m pytest tests/test_leads.py -q
```

The test suite uses mocked Graph API responses only to isolate the HTTP boundary. It does not claim that real platform credentials or live webhooks are configured.
