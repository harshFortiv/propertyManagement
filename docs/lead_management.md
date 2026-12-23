# Multi-channel lead management

## Isolation architecture

Every lead has a `source_channel`. Supported values are `instagram`, `whatsapp`, `facebook`, `website`, `manual`, and `other`. Channel-specific records are never merged by email or phone. A lead is only considered the same webhook event when `source_channel` and `external_lead_id` match.

The backend is the authority for isolation:

- `LeadFilterService` applies channel and user ownership filters.
- `LeadService` enforces lead access and status changes.
- `LeadAssignmentService` restricts assignment to Super Admin.
- `LeadActivityService` records status, assignment and creation activity.
- Integration adapters map platform payloads into `LeadService.create_external`.

Only Super Admin can access lead records. The `require_super_admin` dependency protects every lead route, including analytics and assignment. Regular users receive HTTP 403. Frontend channel tabs are not used as an authorization boundary.

## Database schema

The `leads` table retains existing property-recommendation fields and adds:

| Column | Purpose |
|---|---|
| `source_channel` | Required channel identifier and index |
| `external_lead_id` | Original platform identifier; nullable |
| `source_campaign` | Campaign or form campaign name |
| `source_ad_id` | Platform ad identifier |
| `message` | Original message or lead note |
| `status` | `new`, `contacted`, `interested`, or `converted` |
| `assigned_user_id` | Owning user; nullable |
| `created_at`, `updated_at` | Lead timestamps |

A unique constraint on `(source_channel, external_lead_id)` prevents duplicate webhook ingestion while allowing the same external ID in different channels. `source_channel`, `status`, `assigned_user_id`, and `created_at` are indexed.

`lead_activities` stores `created`, `status_change`, `assignment`, and future interaction events. It references the lead and optional acting user.

Migration: `migrations/versions/20261223_04_add_multichannel_leads.py`.

## API endpoints

All lead endpoints require a Bearer access token and Super Admin role.

| Method | Endpoint | Access |
|---|---|---|
| `GET` | `/api/leads` | Super Admin |
| `GET` | `/api/leads/{lead_id}` | Super Admin |
| `GET` | `/api/leads/channel/{channel}` | Super Admin |
| `POST` | `/api/leads/manual` | Super Admin |
| `PATCH` | `/api/leads/{lead_id}/status` | Super Admin |
| `PATCH` | `/api/leads/{lead_id}/assign` | Super Admin |
| `GET` | `/api/leads/{lead_id}/activities` | Super Admin |
| `GET` | `/api/leads/analytics` | Super Admin |
| `GET` | `/api/leads/analytics/{channel}` | Super Admin |

`GET /api/leads` supports `channel`, `status`, `search`, `sort_by`, `sort_order`, `limit`, and `offset`. Channel-specific endpoints provide the same filtering behavior.

## Analytics

Analytics are calculated from database leads and activities:

- total, new, contacted, interested, converted
- conversion percentage
- average response time from lead creation to the first status-change activity

No synthetic statistics are generated. Channels with no rows report zero values and a null response time.

## Existing website flow

The existing recommendation endpoint creates a `website` lead. Existing property-recommendation fields remain available for compatibility. Manual entry creates a `manual` lead. Website and manual records are independent even if contact details match.

## Tests

`tests/test_leads.py` covers Instagram, WhatsApp, Facebook, website and manual creation, channel filtering, duplicate webhook prevention, cross-channel duplicate contact details, assignment, Regular User restrictions, Super Admin access, invalid signatures, and channel analytics.
