# API Documentation

OpenAPI documentation is available at `/docs`.

- `POST /api/nlp/extract` with `{"text":"I need a 3 BHK in Gurgaon under 1.5 crore"}`
- `POST /api/recommendations` using the existing `preferences`, `lead`, and `limit` payload.
- `POST /api/feedback` with `buyer_key`, `property_id`, `status`, and optional `lead_id`.
- `GET /api/feedback?buyer_key=<key>`
