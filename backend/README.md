# NEXORA AI API (early-stage backend)

A small FastAPI + SQLite foundation for the NEXORA AI asset and incident workflows.

## Run locally

Python 3.11+ is recommended.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `NEXORA_API_KEY` in your shell before starting. The application currently reads environment variables directly; load `.env` values into your environment using your preferred local method.

```bash
export NEXORA_API_KEY='replace-with-a-long-random-secret'
export NEXORA_DATABASE_PATH='./nexora.db'
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

## API authentication

Protected endpoints require:

- `Authorization: Bearer <NEXORA_API_KEY>`
- `X-Tenant-ID: <tenant identifier>`

Every asset and incident query is scoped by tenant ID. **This is a development scaffold, not production authentication.** The shared API key is not a user identity system. Before real customer data: implement OIDC/OAuth2, per-user roles, tenant membership checks, secret management, rate limits, audit logging, migrations, backups, monitoring and security review. Do not expose this demo key in browser code.

## Endpoints

- `GET /health`
- `GET /ready` — returns 200 when API authentication is configured and the database responds; otherwise 503. This is an operational probe, not a production security assessment.
- `GET /api/v1/assets`
- `POST /api/v1/assets`
- `PUT /api/v1/assets/{asset_id}`
- `DELETE /api/v1/assets/{asset_id}`
- `GET /api/v1/incidents`
- `POST /api/v1/incidents`
- `PUT /api/v1/incidents/{incident_id}`
- `DELETE /api/v1/incidents/{incident_id}`

## Tests

```bash
pytest -q
```

## Current limitations

SQLite is for local prototyping. No live AI provider, Microsoft Graph integration, production identity, tenant administration, background jobs or live monitoring is included yet. Those require separate implementation and security validation.
