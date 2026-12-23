# Omnichannel conversation inbox

The inbox separates leads, conversations and messages:

- A lead represents a customer/source record and can have multiple conversations.
- A conversation belongs to exactly one source channel.
- Messages belong to exactly one conversation.
- Channel and user ownership are enforced by FastAPI, not by frontend filtering.

## Database

Migration: `migrations/versions/20261223_05_add_inbox_conversations.py`.

### `conversations`

| Column | Purpose |
|---|---|
| `id` | Conversation primary key |
| `lead_id` | Related lead |
| `source_channel` | One channel: Instagram, WhatsApp, Facebook, website, manual or other |
| `external_conversation_id` | Platform conversation/sender identifier |
| `assigned_user_id` | Current assignee |
| `status` | `open`, `pending`, `resolved`, or `archived` |
| `is_read` | Conversation read state |
| `is_starred`, `is_archived` | Inbox flags |
| `last_message_at` | Latest message timestamp |

A unique constraint on `(source_channel, external_conversation_id)` prevents duplicate platform conversations.

### `messages`

| Column | Purpose |
|---|---|
| `id` | Message primary key |
| `conversation_id` | Related conversation |
| `external_message_id` | Original platform message ID |
| `sender_type` | `customer`, `agent`, or `system` |
| `sender_name` | Display name |
| `message_type` | `text`, `image`, `video`, or `file` |
| `content` | Message text |
| `attachment_url` | Optional attachment URL |
| `delivery_status` | `pending`, `sent`, `delivered`, `read`, or `failed` |
| `is_read` | Message read state |

A unique constraint on `(conversation_id, external_message_id)` prevents duplicate ingestion.

## API

All endpoints require authentication and Super Admin role. Standard routes use a Bearer access token; the SSE route accepts the access token as a query parameter because EventSource cannot set Authorization headers.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/inbox/conversations` | Permitted conversations; supports channel, unread, starred, archived, status, assigned user, search, limit and offset |
| `GET` | `/api/inbox/conversations/{id}` | Conversation details and message history |
| `GET` | `/api/inbox/conversations/{id}/messages` | Message history |
| `POST` | `/api/inbox/conversations/{id}/messages` | Send or retry a message |
| `PATCH` | `/api/inbox/conversations/{id}/read` | Mark read |
| `PATCH` | `/api/inbox/conversations/{id}/status` | Update conversation status |
| `PATCH` | `/api/inbox/conversations/{id}/assign` | Super Admin assignment |
| `PATCH` | `/api/inbox/conversations/{id}/star` | Toggle starred |
| `PATCH` | `/api/inbox/conversations/{id}/archive` | Toggle archived |
| `GET` | `/api/inbox/unread-counts` | Total and per-channel unread counts |
| `GET` | `/api/inbox/events?token=<access>` | SSE event stream |

Only Super Admin can access inbox routes. `require_super_admin` protects every conversation, message, unread-count and SSE endpoint. Regular users receive HTTP 403. The SSE endpoint also checks the token role before creating a stream.

## Inbound processing

The existing platform adapters create or update channel-specific conversations and messages:

- Instagram: supported incoming messaging events and Lead Ads events.
- WhatsApp: Cloud API incoming message events.
- Facebook: supported Messenger events and Lead Ads events.
- Website: existing recommendation/contact lead creation.
- Manual: manual lead creation.

The platform external conversation ID and external message ID are retained. Duplicate webhook retries do not create duplicate messages.

## Outbound delivery

No message is claimed delivered without an official API response.

- Website, manual and other local channels store a backend message with `sent` status.
- WhatsApp uses `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, and optional `WHATSAPP_GRAPH_API_VERSION`.
- Instagram uses `INSTAGRAM_PAGE_ACCESS_TOKEN`, `INSTAGRAM_PAGE_ID`, and optional `INSTAGRAM_GRAPH_API_VERSION`.
- Facebook uses `FACEBOOK_PAGE_ACCESS_TOKEN`, `FACEBOOK_PAGE_ID`, and optional `FACEBOOK_GRAPH_API_VERSION`.

Missing credentials produce HTTP 503 and a persisted `failed` message. The composer exposes a retry action. API failures are not converted into successful delivery.

## Real-time updates

The frontend uses an SSE `EventSource` with automatic reconnect. Events contain only conversation/update metadata; the endpoint filters events by the authenticated user's role and assignment. The UI refreshes conversation and unread data when an event arrives.

## Frontend

The React inbox uses:

- `pages/Inbox.tsx`
- `components/inbox/*`
- `services/inboxService.ts`
- `hooks/useInbox.ts`
- `hooks/useConversation.ts`
- `types/inbox.ts`

The interface provides channel navigation, conversation search/filtering, message history, read state, assignment, status, starred/archive controls, customer details, attachment URLs, retry state, and responsive panels.
