# Fortiv AI Property Recommendation System

Fortiv AI is a full-stack real-estate intelligence application for maintaining property inventory, managing leads and media, producing explainable property recommendations, and supporting authenticated Super Admin and regular-user workflows.

The application combines:

- a FastAPI and SQLAlchemy backend;
- a React 19, TypeScript and Vite frontend;
- SQLite for the default local setup;
- Alembic migrations;
- bcrypt password hashing and JWT access/refresh authentication;
- local filesystem property media storage;
- Docker/Docker Compose deployment.

> This repository is an application MVP. SQLite and local media storage are convenient for development and single-instance deployments; PostgreSQL, object storage and production secrets infrastructure should be added for a horizontally scaled production deployment.

---

## Table of contents

- [Key features](#key-features)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Repository layout](#repository-layout)
- [Prerequisites](#prerequisites)
- [Local setup](#local-setup)
- [Configuration](#configuration)
- [Super Admin bootstrap and password reset](#super-admin-bootstrap-and-password-reset)
- [Database and migrations](#database-and-migrations)
- [Run the application](#run-the-application)
- [Docker and Docker Compose](#docker-and-docker-compose)
- [Authentication and RBAC](#authentication-and-rbac)
- [API reference](#api-reference)
- [Property media](#property-media)
- [CSV inventory import](#csv-inventory-import)
- [Recommendation engine](#recommendation-engine)
- [Frontend](#frontend)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Security notes](#security-notes)
- [Known implementation considerations](#known-implementation-considerations)

---

## Key features

### Inventory and property management

- Shared property inventory visible to authenticated users.
- Add properties.
- Edit properties owned by the current regular user.
- Super Admin edit/delete controls for properties across users.
- Regular-user delete of owned properties.
- Ownership metadata and owner display name.
- Property detail view and shared media gallery.
- CSV inventory import.

### Authentication and authorization

- User registration.
- Login using email or normalized phone number.
- JWT access and refresh tokens.
- Current-user endpoint.
- Password change.
- Regular `user` and `super_admin` roles.
- Backend ownership and role checks.
- Protected frontend routes.
- Super Admin user-management endpoints.
- Environment-variable-based Super Admin bootstrap.
- Controlled existing-Super-Admin password reset.

### Media

- Multiple image and video selection.
- Drag-and-drop media selection.
- Image/video previews.
- Remove selected files before upload.
- Upload progress in the uploader.
- Existing-media management while editing.
- Primary image selection.
- Local UUID-based media filenames.
- Media metadata in SQL; binary files on disk.
- Property media limits and validation.

### Discovery and leads

- Rule-based NLP requirement extraction.
- Explainable weighted property ranking.
- Buyer feedback and preference personalization.
- Lead capture from recommendations, website forms and supported messaging channels.
- Super Admin lead management with channel filters, assignment, status updates and activity history.
- Omnichannel inbox with conversation filters, read/star/archive states and assignment.
- Outbound WhatsApp, Instagram and Facebook messages when channel credentials are configured.
- Integration configuration status and webhook verification for supported channels.
- Inventory, recommendations and dashboard views.

---

## Architecture

```text
Browser
  |
  | React / TypeScript
  v
Vite (development) or Nginx (Docker)  ---- /api ----> FastAPI
                                                        |
                                                        | SQLAlchemy
                                                        v
                                                    SQLite/PostgreSQL

FastAPI -> local property media directory (or future storage adapter)
```

The frontend development server proxies `/api` to `http://127.0.0.1:8000`. The Docker frontend uses Nginx and proxies `/api/` to `http://property-recommendation:8000`.

The backend is modularized around:

- `app/models` — SQLAlchemy models.
- `app/schemas` — Pydantic request/response schemas.
- `app/routes` — FastAPI routes.
- `app/services` — inventory, auth, recommendation, NLP and media logic.
- `app/integrations` — platform-specific Instagram, WhatsApp, Facebook and website adapters.
- `app/services/leads` — channel filtering, lead ownership, assignment and activity logic.
- `app/services/inbox` — conversation/message ownership, read state, assignment and outbound delivery.
- `app/routes/inbox.py` — authenticated conversation inbox API and SSE updates.
- `app/routes/integrations.py` — Super Admin-only integration configuration status.
- `app/db` — engine/session setup.
- `migrations` — Alembic migrations.
- `frontend/src` — React application.

---

## Technology stack

### Backend

- Python 3.11+ recommended (Docker currently uses Python 3.12).
- FastAPI.
- SQLAlchemy 2.
- Pydantic 2.
- Alembic.
- python-jose for JWT.
- Passlib/bcrypt for password hashing.
- python-multipart for uploads.
- pytest/httpx for tests.
- Pillow for optional image thumbnail generation.
- HTTPX for outbound integration requests.

### Frontend

- React 19.
- React Router.
- TypeScript.
- Vite.
- Axios.
- Tailwind CSS.
- Lucide icons.

---

## Repository layout

```text
.
├── app/
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   └── session.py
│   ├── models/
│   │   ├── user.py
│   │   ├── property.py
│   │   ├── property_media.py
│   │   ├── lead.py
│   │   └── feedback.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── api.py
│   │   ├── media.py
│   │   └── pages.py
│   ├── schemas/
│   ├── services/
│   │   ├── auth/
│   │   ├── media/
│   │   ├── nlp/
│   │   ├── recommendation/
│   │   ├── inventory.py
│   │   └── lead.py
│   ├── main.py
│   └── seed.py
├── frontend/
│   ├── src/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── vite.config.ts
├── migrations/
│   └── versions/
├── tests/
├── storage/
│   └── properties/
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

Actual paths should be treated as authoritative if this README and a later code change differ.

---

## Prerequisites

For local development:

- Python 3.11 or newer.
- Node.js 22 and npm (Node 22 is used by the frontend Docker build).
- A virtual-environment tool such as `venv`.
- Optional: Docker Desktop or Docker Engine for Compose deployment.

For Windows PowerShell, activate a virtual environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

---

## Local setup

### 1. Create the backend environment

From the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Initialize or seed the database

The application has local compatibility startup database/table creation. For normal local use, run:

```bash
python -m app.seed
```

Apply Alembic migrations for migration-managed deployments:

```bash
alembic upgrade head
```

Do not run `Base.metadata.drop_all`, recreate/delete the SQLite database, or manually remove `property_recommendations.db` as an upgrade step. Existing users, properties, leads and media metadata should be preserved.

### 3. Install the frontend

```bash
cd frontend
npm install
# or, when package-lock.json should be authoritative:
npm ci
cd ..
```

---

## Configuration

Environment variables are read by the backend. Values are examples only; use secrets management outside development.

### Database

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///<project>/property_recommendations.db` | SQLAlchemy database URL |

Example PostgreSQL URL:

```text
postgresql+psycopg2://user:password@host:5432/database
```

The repository's migrations, SQLite assumptions and Docker setup should be validated before changing the default database to PostgreSQL.

### Authentication

| Variable | Default | Purpose |
|---|---|---|
| `JWT_SECRET_KEY` | development fallback | JWT signing secret |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access-token lifetime |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh-token lifetime |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | Comma-separated allowed browser origins |

Set a strong, stable `JWT_SECRET_KEY` for every shared/deployed environment. Changing it invalidates issued tokens.

### Super Admin bootstrap

| Variable | Purpose |
|---|---|
| `SUPERADMIN_NAME` | Initial Super Admin display name |
| `SUPERADMIN_EMAIL` | Initial Super Admin email |
| `SUPERADMIN_PHONE` | Initial Super Admin phone |
| `SUPERADMIN_PASSWORD` | Initial or controlled reset password |
| `SUPERADMIN_PASSWORD_RESET` | Set `true`, `1`, or `yes` to reset an existing Super Admin password during startup |

Never commit real passwords or secrets.

### Media storage

| Variable | Default | Purpose |
|---|---|---|
| `PROPERTY_MEDIA_ROOT` | `<project>/storage/properties` | Local media storage root |

### Multi-channel lead integrations

| Variable | Purpose |
|---|---|
| `INSTAGRAM_APP_SECRET` | HMAC webhook signature secret |
| `INSTAGRAM_VERIFY_TOKEN` | Instagram webhook challenge token |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram Graph API access token |
| `INSTAGRAM_GRAPH_API_VERSION` | Instagram Graph API version, for example `v21.0` |
| `INSTAGRAM_PAGE_ACCESS_TOKEN` | Instagram messaging page access token |
| `INSTAGRAM_PAGE_ID` | Instagram account/page ID used for messaging |
| `WHATSAPP_APP_SECRET` | HMAC webhook signature secret |
| `WHATSAPP_VERIFY_TOKEN` | WhatsApp webhook challenge token |
| `WHATSAPP_ACCESS_TOKEN` | WhatsApp Cloud API access token for outbound messaging |
| `WHATSAPP_PHONE_NUMBER_ID` | WhatsApp Cloud API phone number ID for outbound messaging |
| `WHATSAPP_GRAPH_API_VERSION` | WhatsApp Graph API version, for example `v21.0` |
| `FACEBOOK_APP_SECRET` | HMAC webhook signature secret |
| `FACEBOOK_VERIFY_TOKEN` | Facebook webhook challenge token |
| `FACEBOOK_ACCESS_TOKEN` | Facebook Graph API access token |
| `FACEBOOK_GRAPH_API_VERSION` | Facebook Graph API version, for example `v21.0` |
| `FACEBOOK_PAGE_ACCESS_TOKEN` | Facebook Page access token for Messenger |
| `FACEBOOK_PAGE_ID` | Facebook Page ID used for Messenger |

Do not commit live tokens or application secrets. Webhooks remain disabled with explicit configuration errors until the required environment variables are present.

### Lead and inbox access control

Lead Management, Omnichannel Inbox, lead analytics, conversation/message operations and integration settings are Super Admin-only. The backend applies `require_super_admin` to every corresponding route, and the frontend uses `RoleGuard` and role-aware navigation. Regular users receive HTTP 403 from these APIs, while unauthenticated requests receive HTTP 401.

Regular users continue to access the property dashboard, shared inventory, their own property management, recommendations, property details and profile. Property ownership permissions remain unchanged.

### Profile and recommendation buyer details

The Profile page exposes only name, email and phone number. Authenticated users can edit all three fields through `PATCH /api/auth/me`. Email and phone uniqueness are enforced, and phone numbers are normalized consistently with registration.

The Property Recommendations buyer fields are initialized from the authenticated user's profile. Users can edit those fields before submitting recommendations; changes apply only to that recommendation request and do not modify the saved profile.

For lead isolation, API details and webhook setup, see:

- [Lead management architecture](docs/lead_management.md)
- [Channel integrations](docs/channel_integrations.md)
- [Webhook setup](docs/webhook_setup.md)
- [Omnichannel inbox](docs/inbox.md)

Docker mounts `property_media:/app/storage/properties`.

### PowerShell environment example

```powershell
$env:DATABASE_URL = "sqlite:///C:/path/to/property_recommendations.db"
$env:JWT_SECRET_KEY = "<long-random-secret>"
$env:CORS_ALLOWED_ORIGINS = "http://localhost:5173"
$env:PROPERTY_MEDIA_ROOT = "C:/path/to/property-media"

$env:SUPERADMIN_NAME = "Central Administrator"
$env:SUPERADMIN_EMAIL = "admin@example.com"
$env:SUPERADMIN_PHONE = "+919876543210"
$env:SUPERADMIN_PASSWORD = "<strong-password>"
```

An environment variable set in one PowerShell process is not automatically available to another process. Set variables in the shell that starts the backend or pass them through Docker/secret infrastructure.

---

## Super Admin bootstrap and password reset

On startup, the application looks for an account whose role is `super_admin`.

### Creating the initial account

If no Super Admin exists and all required bootstrap variables are supplied, it creates the initial account. Ordinary registration cannot assign `super_admin`.

```powershell
$env:SUPERADMIN_NAME = "Central Administrator"
$env:SUPERADMIN_EMAIL = "admin@example.com"
$env:SUPERADMIN_PHONE = "+919876543210"
$env:SUPERADMIN_PASSWORD = "<strong-password>"
```

Start the backend, then sign in with the configured email or a supported equivalent phone format.

If no Super Admin exists but bootstrap variables are missing, startup will not create the account silently. The application should report/configuration should be reviewed before expecting login.

### Existing account behaviour

Existing Super Admin accounts are **not** automatically updated solely because bootstrap variables are present. This prevents unexpected credential changes on every restart.

Startup logs indicate when an existing account was found and that bootstrap variables will not be applied automatically.

### Controlled startup reset

To reset an existing Super Admin password once:

```powershell
$env:SUPERADMIN_PASSWORD_RESET = "true"
$env:SUPERADMIN_PASSWORD = "<new-strong-password>"
```

Start the application. Remove `SUPERADMIN_PASSWORD_RESET` after the reset. The password is hashed and is not logged.

Avoid leaving reset variables enabled in a persistent shell or deployment secret store.

### Authenticated password reset

A Super Admin can reset an account password through:

```text
POST /api/users/{user_id}/password-reset
Authorization: Bearer <super-admin-access-token>
Content-Type: application/json

{"new_password":"<strong-password>"}
```

The password must be 8–128 characters. This endpoint is separate from a user's normal current-password change endpoint.

### Phone formats

The backend normalizes supported Indian input formats consistently:

- `9876543210`
- `919876543210`
- `+919876543210`

The canonical stored format is intended to be international E.164-style `+...` for newly registered accounts. International numbers are supported when they match the configured phone pattern. If legacy records have different formats, startup/login code handles compatible candidates where possible and logs normalization collisions instead of overwriting/deleting users.

The live database may contain legacy records that differ in format. Do not manually delete or merge records unless duplicates are deliberately reconciled and backed up.

---

## Database and migrations

The default SQLite database is `property_recommendations.db` at the project root.

Alembic configuration is in `alembic.ini`, with migration scripts in `migrations/versions`.

Common commands:

```bash
alembic current
alembic heads
alembic upgrade head
alembic downgrade -1
```

To create a migration after intentional model changes:

```bash
alembic revision --autogenerate -m "describe change"
```

Review generated migrations carefully, especially:

- SQLite ALTER TABLE limitations;
- existing-property owner backfill;
- unique constraints;
- nullable-to-non-nullable changes;
- media/property foreign keys.

Startup includes compatibility code for selected existing property-owner data and table creation. Migrations remain the recommended deployment mechanism.

---

## Run the application

### Backend

From the repository root:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Using the virtual-environment Python explicitly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Useful URLs:

- API root: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Legacy/Jinja pages: `/`
- Frontend proxy target: `/api`

### Frontend

In another terminal:

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173`.

Vite proxies `/api` to `http://127.0.0.1:8000`.

Type-check and build:

```bash
cd frontend
npm run build
```

The build runs `tsc -b` followed by Vite. Preview a build with:

```bash
npm run preview
```

---

## Docker and Docker Compose

The root Compose file runs:

- `property-recommendation` on host port `8000`;
- `frontend` on host port `5173`;
- a named `property_media` volume mounted at `/app/storage/properties`.

Start:

```bash
docker compose up --build
```

Run in the background:

```bash
docker compose up -d --build
```

Stop:

```bash
docker compose down
```

To remove the media volume too:

```bash
docker compose down -v
```

This deletes uploaded media persisted in the named volume. Do not use this command unless media deletion is intentional.

Open:

- frontend: `http://localhost:5173`
- backend: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`

### Passing environment variables to Compose

The current Compose file should be extended with `environment:` entries or an env_file for authentication and media settings, for example:

```yaml
services:
  property-recommendation:
    environment:
      JWT_SECRET_KEY: ${JWT_SECRET_KEY}
      SUPERADMIN_NAME: ${SUPERADMIN_NAME}
      SUPERADMIN_EMAIL: ${SUPERADMIN_EMAIL}
      SUPERADMIN_PHONE: ${SUPERADMIN_PHONE}
      SUPERADMIN_PASSWORD: ${SUPERADMIN_PASSWORD}
      PROPERTY_MEDIA_ROOT: /app/storage/properties
```

Set those values in the shell or an uncommitted `.env` file. Docker Compose variable interpolation and `.env` behaviour should be checked for the target Compose version.

The Docker backend image copies the repository and runs `python -m app.seed` during image build. Confirm that seeding is appropriate for the target environment; production database seeding should be controlled separately.

---

## Authentication and RBAC

### Roles

#### Super Admin

The central Super Admin can:

- manage users;
- activate/deactivate users;
- reset user passwords;
- view shared inventory;
- add properties;
- edit/delete properties;
- manage property media;
- access Super Admin-only routes.

#### Regular user

A regular user can:

- register/login;
- view shared inventory;
- add properties;
- edit/delete properties it owns;
- manage media for properties it owns;
- view its own profile;
- use recommendation/NLP/lead functionality.

Ownership is checked on the backend. Frontend controls are not an authorization boundary.

### Property permission matrix

| Operation | Regular owner | Regular non-owner | Super Admin |
|---|---:|---:|---:|
| View property | Yes | Yes | Yes |
| Add property | Yes | Yes | Yes |
| Edit property | Yes | No | Yes |
| Delete property | Yes | No | Yes |
| Manage own media | Yes | No | Yes |
| Manage another user's media | No | No | Yes |

New properties derive `owner_id` from the authenticated JWT. Request owner values must not be trusted.

### JWT strategy

The backend creates access and refresh JWTs. Clients send the access token as:

```text
Authorization: Bearer <access-token>
```

Tokens contain user/role identity claims and type/expiration claims. Backend account checks also verify that the referenced user exists and is active.

The repository currently stores frontend tokens in browser `localStorage`. This is convenient but not the strongest production browser-token strategy. For production, prefer a carefully designed secure-cookie/refresh strategy, CSRF protections and server-side refresh revocation according to threat requirements.

Frontend logout is client-side in the current implementation; logout should be upgraded with server-side refresh/session revocation if a stronger revoked-session model is required.

### Login failure behaviour

Frontend users receive generic invalid-credentials responses. Server logs can distinguish unknown account, incorrect password and inactive-account conditions without recording passwords or secrets.

Do not copy passwords, JWTs or reset secrets into logs.

---

## API reference

### Authentication

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | No | Register regular user |
| POST | `/api/auth/login` | No | Login with email or phone |
| POST | `/api/auth/refresh` | Refresh token body | Return access token |
| POST | `/api/auth/logout` | No/current implementation | Logout response |
| GET | `/api/auth/me` | Bearer | Current user |
| PATCH | `/api/auth/me` | Bearer | Update current profile |
| PUT | `/api/auth/change-password` | Bearer | Change own password |

Registration example:

```json
{
  "full_name": "Example User",
  "email": "user@example.com",
  "phone_number": "+919876543210",
  "password": "StrongPassword1!"
}
```

Login example:

```json
{
  "identifier": "user@example.com",
  "password": "StrongPassword1!"
}
```

Phone login accepts supported normalized equivalents depending on stored/legacy formats.

### Super Admin user management

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/api/users` | Super Admin | List users |
| GET | `/api/users/me` | Authenticated | Own profile |
| GET | `/api/users/{user_id}` | Super Admin | User detail |
| PATCH | `/api/users/{user_id}/status` | Super Admin | Activate/deactivate |
| DELETE | `/api/users/{user_id}` | Super Admin | Delete user safely |
| POST | `/api/users/{user_id}/password-reset` | Super Admin | Reset password |

Status request example:

```json
{"is_active": false}
```

### Properties

| Method | Endpoint | Auth/permission |
|---|---|---|
| GET | `/api/properties` | Authenticated |
| POST | `/api/properties` | Authenticated |
| PATCH | `/api/properties/{property_id}` | Super Admin or owner |
| DELETE | `/api/properties/{property_id}` | Super Admin or owner |
| POST | `/api/inventory/import` | Existing route (check deployment auth middleware) |

Property create/update fields include:

- `title`
- `location`
- `price`
- `bhk`
- `carpet_area`
- `property_type`
- `possession_date`
- `amenities`
- `description`
- `status`

Do not send `owner_id` as an ownership authority. The backend derives ownership for property creation and should discard untrusted owner fields.

### NLP and recommendations

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/nlp/extract` | Extract buyer preferences |
| POST | `/api/recommendations` | Ranked property recommendations |
| POST | `/api/feedback` | Store buyer feedback |
| GET | `/api/feedback?buyer_key=...` | Retrieve feedback |

Recommendation and NLP routes are kept separate from the matching/ranking engine.

### Leads, integrations and inbox

The following routes require a Super Admin account:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/leads` | List and filter leads |
| GET | `/api/leads/analytics` | Aggregate lead analytics |
| GET | `/api/leads/channel/{channel}` | List leads for a channel |
| POST | `/api/leads/manual` | Create a manual lead |
| PATCH | `/api/leads/{lead_id}/status` | Update lead status |
| PATCH | `/api/leads/{lead_id}/assign` | Assign a lead |
| GET | `/api/leads/{lead_id}/activities` | Read lead activity history |
| GET | `/api/inbox/conversations` | List and filter conversations |
| GET | `/api/inbox/unread-counts` | Read unread counts by channel |
| POST | `/api/inbox/conversations/{conversation_id}/messages` | Send an outbound message |
| PATCH | `/api/inbox/conversations/{conversation_id}/read` | Mark a conversation read |
| PATCH | `/api/inbox/conversations/{conversation_id}/status` | Update conversation status |
| PATCH | `/api/inbox/conversations/{conversation_id}/assign` | Assign a conversation |
| PATCH | `/api/inbox/conversations/{conversation_id}/star` | Star or unstar a conversation |
| PATCH | `/api/inbox/conversations/{conversation_id}/archive` | Archive or restore a conversation |
| GET | `/api/integrations/status` | Read integration configuration status |

The inbox also exposes `/api/inbox/events`, an authenticated Server-Sent Events stream for live updates.

---

## Property media

### Supported formats and limits

Images:

- JPG
- JPEG
- PNG
- WEBP
- maximum 15 images/property;
- maximum 10 MB/image.

Videos:

- MP4
- WEBM
- MOV
- maximum 3 videos/property;
- maximum 100 MB/video.

Validation should not rely on filename or browser MIME alone. The backend uses extension/MIME and file-signature/content checks.

### Media API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/properties/{property_id}/media` | Multipart upload |
| GET | `/api/properties/{property_id}/media` | List property media |
| DELETE | `/api/properties/{property_id}/media/{media_id}` | Delete media |
| PATCH | `/api/properties/{property_id}/media/{media_id}/primary` | Set primary image |
| PATCH | `/api/properties/{property_id}/media/reorder` | Reorder media |
| GET | `/api/media/{media_id}/file` | Serve media |

Multipart upload field name:

```text
files
```

Example with curl:

```bash
curl -H "Authorization: Bearer <token>" \
  -F "files=@photo1.jpg" \
  -F "files=@photo2.png" \
  http://localhost:8000/api/properties/1/media
```

### Storage

Default layout:

```text
storage/
└── properties/
    ├── images/
    ├── videos/
    └── thumbnails/
```

Database rows store media metadata and storage references, not large binaries.

UUID-based filenames prevent use of user-supplied filenames as storage names.

The Docker named volume persists media separately from application/container temporary files.

---

## CSV inventory import

Endpoint:

```text
POST /api/inventory/import
```

Use multipart field `file`.

Required CSV headers:

```text
title,location,price,bhk,carpet_area
```

Other used headers:

```text
property_type,possession_date,amenities,description,status
```

Example:

```csv
title,location,price,bhk,carpet_area,property_type,possession_date,amenities,description,status
"Sunset Homes","Powai",15000000,2,760,Apartment,2026-10-31,"Parking|Gym","Near metro","active"
```

Amenities should be pipe-separated for each CSV row. Prices are INR.

---

## Recommendation engine

The NLP service extracts structured requirements from natural-language text. The recommendation engine remains deterministic and is not represented as an ML-trained model.

Default ranking components are:

- budget;
- location;
- configuration;
- carpet area;
- property type;
- amenities;
- possession.

Inactive/sold properties are excluded. Each component produces a score, properties are weighted and explainable reasons/ranking breakdowns are returned.

Media and authentication changes should not alter recommendation scoring; media is discovery presentation data.

---

## Frontend

Frontend entry points include:

- Login.
- Register.
- Dashboard.
- Recommendations.
- Property inventory.
- My Properties.
- Property detail/gallery.
- Lead Management.
- Lead Analytics.
- Omnichannel Inbox.
- Integration Settings.
- Profile.
- Super Admin user management.

Authenticated routing is enforced with frontend guards. Backend authorization remains mandatory.

Regular users:

- see shared inventory;
- can add properties;
- can edit/delete owned properties;
- should not see/receive edit capability for non-owned listings.

Super Admin:

- can edit/delete across properties;
- can access user management.

The frontend media and edit flows are in `frontend/src/pages/Properties.tsx`, `frontend/src/components/properties`, and related services.

---

## Testing

Backend:

```bash
pytest -q
```

Focused authentication tests:

```bash
pytest tests/test_auth_rbac.py -q
```

Test media with temporary directories and do not write test uploads to production storage.

Frontend type-check and build:

```bash
cd frontend
npm run build
```

Common test coverage areas:

- registration and duplicate identities;
- email and phone login;
- incorrect/inactive-account handling;
- JWT and refresh;
- Super Admin restrictions;
- owned/non-owned property edit/delete;
- media ownership;
- media validation and limits;
- multichannel lead filtering, assignment and activity;
- conversation inbox operations and live events;
- recommendation/NLP regressions;
- frontend production build.

After changes, run:

```bash
pytest -q
cd frontend
npm run build
```

---

## Troubleshooting

### Frontend says Invalid credentials

Check:

1. Backend process started with the same database and environment as expected.
2. Super Admin account exists in that database.
3. Email/phone format matches a stored account or supported legacy format.
4. Password belongs to that existing account.
5. Account is active.
6. `JWT_SECRET_KEY` is stable.
7. Frontend is proxying `/api` to the backend.

An existing Super Admin password is not automatically changed from bootstrap variables. Use controlled `SUPERADMIN_PASSWORD_RESET=true` or an authenticated reset mechanism.

### Phone login ambiguity or startup normalization collision

Legacy phone records may represent the same number with:

- `9876543210`
- `919876543210`
- `+919876543210`

Do not delete or merge accounts automatically. Review duplicate underlying numbers and reconcile deliberately. Backup the database first.

### Backend cannot be reached

- verify port `8000` is not occupied;
- verify CORS origin;
- verify Vite proxy/Docker Nginx proxy;
- inspect backend startup logs;
- open `/docs` to confirm FastAPI is running.

### Docker cannot connect or media is lost

- verify Docker Desktop/Engine is running;
- run `docker compose config`;
- do not use `docker compose down -v` if media should persist;
- verify `property_media` is mounted at `/app/storage/properties`;
- verify backend environment variables in the Compose service.

### Frontend build fails

- run `npm ci`;
- confirm Node/npm versions;
- run `npm run build`;
- inspect TypeScript errors before Vite output.

---

## Security notes

- Never commit passwords, JWT secrets or reset secrets.
- Use HTTPS and strong random JWT secrets in deployed environments.
- Never store plaintext passwords.
- Keep bcrypt/passlib and JWT dependencies updated.
- Keep role/owner fields out of ordinary registration/property payload authority.
- Enforce all checks on the backend.
- Validate file extension, MIME and content/signature.
- Avoid path traversal and directory-listing exposure.
- Use range-aware serving for browser-compatible video playback where implemented.
- Restrict CORS and proxy exposure.
- Add rate limiting, refresh revocation and audit logs for production.
- Consider secure HttpOnly cookies rather than `localStorage` for sensitive production deployments.
- Restrict Docker socket/cloud metadata access and media volume permissions.

---

## Known implementation considerations

- Local SQLite and startup table compatibility are convenient but should not be treated as a production migration strategy.
- Existing regular-user edit capability differs from earlier drafts that said regular users could not edit. The current backend property route allows owners to edit their own listings.
- User deletion property ownership handling should be reviewed carefully for production; do not silently delete properties when removing users.
- Server-side refresh/logout revocation and mature secure-cookie CSRF handling may require additional implementation.
- Media range requests, full-screen galleries and thumbnail-generation quality should be tested against real browser formats.
- Docker environment/secret passing must be configured explicitly; Compose does not infer host shell variables unless passed/interpolated.
- The Docker image runs seed/build-time behavior that may be unsuitable for all production databases.

---

## License

Add the project's intended license here. No license is asserted by this README alone.
