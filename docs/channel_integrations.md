# Channel integrations

The system uses separate adapters. No platform is simulated or activated without credentials.

## Instagram

`app/integrations/instagram/` contains the webhook verifier and adapter.

- Supports Meta Instagram webhook payloads with `object: "instagram"`.
- Supports supported `leadgen` changes and incoming `messaging` events.
- Lead Ads `leadgen_id` values are fetched from the official Meta Graph API.
- `INSTAGRAM_APP_SECRET` validates `X-Hub-Signature-256`.
- `INSTAGRAM_ACCESS_TOKEN` and `INSTAGRAM_GRAPH_API_VERSION` are required for Lead Ads detail retrieval.
- `INSTAGRAM_PAGE_ACCESS_TOKEN` and `INSTAGRAM_PAGE_ID` are required for supported Instagram messaging replies.
- `INSTAGRAM_VERIFY_TOKEN` is required for challenge verification.

Instagram messages can be stored from a signed webhook without a lead detail fetch when the message payload contains enough information. Leadgen detail retrieval is never faked.

## WhatsApp

`app/integrations/whatsapp/` contains the webhook verifier and adapter.

- Supports WhatsApp Business Cloud API payloads with `object: "whatsapp_business_account"`.
- Maps `contacts[].profile.name`, `contacts[].wa_id`, message `id`, `from`, and text body.
- `WHATSAPP_APP_SECRET` validates the HMAC signature.
- `WHATSAPP_VERIFY_TOKEN` validates the challenge.
- `WHATSAPP_ACCESS_TOKEN` and `WHATSAPP_PHONE_NUMBER_ID` are kept as environment variables for official Cloud API outbound operations. Incoming message ingestion uses the signed webhook payload.
- Outbound replies require `WHATSAPP_GRAPH_API_VERSION` if a non-default Graph API version is needed.

## Facebook

`app/integrations/facebook/` contains the webhook verifier and adapter.

- Supports Facebook Lead Ads payloads with `object: "page"` and `field: "leadgen"`.
- Fetches lead details from the official Graph API using `leadgen_id`.
- `FACEBOOK_APP_SECRET` validates the HMAC signature.
- `FACEBOOK_VERIFY_TOKEN` validates the challenge.
- `FACEBOOK_ACCESS_TOKEN` and `FACEBOOK_GRAPH_API_VERSION` are required for lead detail retrieval.
- `FACEBOOK_PAGE_ACCESS_TOKEN` and `FACEBOOK_PAGE_ID` are required for Messenger replies.

The Graph API request uses `fields=created_time,ad_id,form_id,field_data`.

## Website

`app/integrations/website/service.py` creates `website` leads. Existing recommendation forms call this service through `app/services/lead.py`. Website form payloads cannot override `source_channel`.

## Manual entry

`POST /api/leads/manual` creates `manual` leads. Regular users are assigned to themselves. Super Admin may specify `assigned_user_id`.

## Future platforms

Use `source_channel: "other"` for future platform adapters. Add a dedicated adapter directory and service rather than placing platform logic in a shared route. Google Ads and LinkedIn integrations should use their official APIs and signed webhook or polling mechanisms when credentials are available.
