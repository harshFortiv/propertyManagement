# Fortiv AI Property Recommendation System

## NLP and advanced ranking upgrade

The backend now includes a modular, rule-based natural-language pipeline in `app/services/nlp/` and a weighted ranking engine in `app/services/recommendation/`. The NLP pipeline extracts cities/localities, BHK, Indian currency budgets, area, property types, amenities and possession dates; it is designed for future spaCy, transformer or local Ollama adapters. This implementation is deterministic and is not ML-trained.

The ranking engine has budget, location, configuration, area, amenity and possession components (25/25/15/10/15/10 by default). All components are 0-100 and weighted components must sum to 100. Properties with inactive/sold status are excluded. Stored feedback supports transparent preference adaptation.

### New APIs
- `POST /api/nlp/extract` — extract structured preferences from text.
- `POST /api/recommendations` — rank properties (existing API remains compatible).
- `POST /api/feedback` — create buyer feedback (`Interested`, `Not Interested`, `Shortlisted`, `Contacted`).
- `GET /api/feedback?buyer_key=...` — retrieve buyer feedback.

### Database migrations
Alembic configuration is in `alembic.ini` with migrations in `migrations/`. Run `alembic upgrade head`. Startup also uses SQLAlchemy metadata creation for local compatibility.

## React frontend

The production React 19 interface is in `frontend/`. It connects to the existing FastAPI routes through the `/api` Vite proxy.

### Frontend setup
```bash
cd frontend
npm install
npm run dev
```

With the backend running at `http://127.0.0.1:8000`, open `http://127.0.0.1:5173`. Vite forwards `/api` requests to FastAPI. To type-check and create a production build:
```bash
npm run build
```

### Docker
The root `docker-compose.yml` runs both services:
```bash
docker compose up --build
```
The frontend is available at `http://localhost:5173` and proxies `/api` to the backend container.

### Property media

- Supported images: JPG/JPEG, PNG, WEBP (maximum 15 per property, 10 MB each).
- Supported videos: MP4, WEBM, MOV (maximum 3 per property, 100 MB each).
- Media is validated using extension, MIME type and file signatures. UUID filenames are stored on local disk under `storage/properties/{images,videos}`; database rows store metadata and storage references only.
- API: `POST`, `GET`, `DELETE /api/properties/{property_id}/media[/{media_id}]`; `PATCH /api/properties/{property_id}/media/{media_id}/primary`; `PATCH /api/properties/{property_id}/media/reorder`; `GET /api/media/{media_id}/file`.
- Set `PROPERTY_MEDIA_ROOT` to change the local media root (default `<project>/storage/properties`). Docker mounts `property_media:/app/storage/properties`, separate from application/container temporary files.
- Frontend inventory, add/edit media dialogs, property details and recommendation cards use the media API. Uploaded media persists across backend container restarts when Docker's `property_media` volume is retained.

### Backend integration
- `GET /api/properties` — inventory and dashboard data
- `POST /api/properties` — add inventory
- `POST /api/inventory/import` — multipart CSV upload
- `POST /api/recommendations` — score inventory and optionally register the buyer lead
- `GET /api/leads` — registered lead requirements

The dashboard derives location and budget distributions from available property records. The backend does not expose recommendation history, so the recent recommendation activity panel shows available registered buyer requirements rather than inventing historical recommendations.

A modular MVP inspired by Fortiv Solutions' AI Property Recommendation workflow. It captures buyer requirements, ranks available inventory across budget, micro-location, BHK, carpet area, property type, amenities and possession timeline, and stores leads plus recommendation history.

## Stack
- Python 3.11+
- FastAPI + Jinja2 (web frontend)
- SQLAlchemy + SQLite (easy local setup; PostgreSQL-ready)
- Pydantic validation
- Pytest

## Features
- Buyer requirement form and ranked property recommendations
- Explainable weighted matching score and match reasons
- Lead capture and recommendation history
- Property inventory list, create and CSV import
- Search/filter inventory and API endpoints
- Responsive dashboard UI
- Seed dataset for Mumbai locations
- Modular services, schemas, models, routes and tests

> This is a working MVP using seeded/sample inventory, not a production CRM or WhatsApp integration. The scoring engine is deterministic and explainable; connect real inventory/CRM/channel APIs before production use.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

## Authentication and RBAC

Set the following environment variables before startup:

- `JWT_SECRET_KEY`: strong random JWT signing key (required outside development).
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` (default `30`)
- `JWT_REFRESH_TOKEN_EXPIRE_DAYS` (default `7`)
- `SUPERADMIN_NAME`, `SUPERADMIN_EMAIL`, `SUPERADMIN_PHONE`, `SUPERADMIN_PASSWORD`: bootstrap central Super Admin. No hardcoded credentials are used.
- `CORS_ALLOWED_ORIGINS` (default `http://localhost:5173`)

On startup, if no Super Admin exists and all bootstrap variables are supplied, the initial Super Admin is created. Legacy properties without ownership are assigned to that administrator. Passwords are bcrypt-hashed and JWT access/refresh tokens are required for protected endpoints.

Existing Super Admin accounts are not updated automatically. Set `SUPERADMIN_PASSWORD_RESET=true` together with `SUPERADMIN_PASSWORD` to intentionally reset the existing Super Admin password during startup. The password is never logged. An authenticated Super Admin can also reset a user password with `POST /api/users/{user_id}/password-reset`.

Roles:
- `super_admin`: manage users and all properties/media.
- `user`: shared inventory visibility, add/delete own properties, and manage media on own properties. Regular users cannot edit properties.

Authentication API:
- `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/refresh`, `POST /api/auth/logout`
- `GET /api/auth/me`, `PUT /api/auth/change-password`

Super Admin user management:
- `GET /api/users`, `GET /api/users/{user_id}`, `PATCH /api/users/{user_id}/status`, `DELETE /api/users/{user_id}`

Run migrations after upgrading:

```bash
alembic upgrade head
```

## Run tests
```bash
pytest -q
```

## CSV import
Upload a CSV at `/inventory/import`. Required headers: `title,location,price,bhk,carpet_area,property_type, possession_date` (space before possession_date is not required). Optional: `amenities,description,status,latitude,longitude`. Amenities can be pipe-separated, e.g. `Parking|Gym|Pool`. Price is in INR.

## Project structure
```text
app/
  core/config.py
  db/session.py
  models/property.py
  models/lead.py
  schemas/property.py
  schemas/lead.py
  services/recommendation.py
  services/inventory.py
  services/lead.py
  routes/pages.py
  routes/api.py
  templates/
  static/
  main.py
  seed.py
tests/
```

## Recommendation model
Default weights: budget 30%, location 25%, BHK 15%, area 10%, property type 5%, amenities 10%, possession 5%. Hard exclusions (inactive listing, incompatible property type when specified) are removed; remaining preferences contribute a 0–100 score. Results include match reasons and are sorted by score.

## Production next steps
1. Replace SQLite with PostgreSQL and configure migrations.
2. Add authentication, role-based access, audit logs and tenant isolation.
3. Connect CRM (e.g. Zoho, HubSpot, LeadSquared) through secure adapters.
4. Add WhatsApp/email integrations with consent and templates.
5. Add geospatial distance, project/unit hierarchy, pricing breakdown and availability sync.
6. Add monitoring, rate limiting, secrets management and deployment configuration.
#   p r o p e r t y M a n a g e m e n t  
 