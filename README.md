# NEXORA AI — IT Operations Workspace

[![CI](https://github.com/anslemdavid/nexora-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/anslemdavid/nexora-ai/actions/workflows/ci.yml)

**Product stage:** interactive front-end prototype / product discovery artifact  
**Working positioning:** an AI-assisted IT operations workspace for small and medium-sized businesses.

> This repository is a demonstration, not a production IT management or cybersecurity system. It contains fictional sample records. It does not connect to real devices, networks, Microsoft 365, cloud services, identity providers, ticketing systems or an AI model.

## Run the prototype

The original static prototype can be served without a build step:

```bash
python -m http.server 8000
```

Open `http://localhost:8000` and select `index.html` if needed. Opening the file directly also works in modern browsers, although serving it locally is preferable.

## Run the Python/SQLite application

For persistent assets and incidents, tenant-scoped demo authentication, and the backend APIs:

```bash
cd nexora-ai
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` and sign in with:

- Email: `admin@nexora.local`
- Password: `NexoraDemo!`

The development database is created as `nexora.db`. The Flask demo generates a random session-signing key when `NEXORA_SECRET_KEY` is unset, so sessions expire on restart. The server binds to localhost with debug mode disabled. This remains a development foundation, not a production authentication or deployment system.

## Run the attached FastAPI/SQLite API foundation

The attached backend is also included at [`backend/`](backend/) as a separate early-stage API foundation. It provides versioned `/api/v1` asset and incident endpoints, Pydantic request validation, tenant headers and API-key authentication.

```bash
cd backend
python -m pip install -r requirements.txt
set NEXORA_API_KEY=replace-with-a-long-random-secret
set NEXORA_DATABASE_PATH=./nexora.db
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

`GET /health` is a liveness check. `GET /ready` checks whether the API key is configured and the database can be reached; it returns HTTP 503 when either check fails. Passing readiness only means the API can serve requests—it does **not** mean the product is secure or production-ready.

The API expects:

- `Authorization: Bearer <NEXORA_API_KEY>`
- `X-Tenant-ID: <tenant identifier>`

Run its tests from the backend directory:

```bash
python -m pytest -q
```

The FastAPI backend is an API scaffold, not yet connected to the browser prototype and not a production identity or tenant-management system. The Flask application at the project root is separate and remains the runnable prototype/server foundation.

## Current prototype capabilities

- Responsive workspace with Overview, Assets, Incidents, Infrastructure, Security, Reports, AI Assistant, Automation and Settings sections.
- Asset create, edit, delete, search and status filtering.
- Incident create, update, search and priority/status filtering.
- Rule-based assistant responses generated from local demo records (not generative AI).
- Security checklist state changes.
- CSV export for assets and incidents.
- JSON backup export and validated JSON backup import.
- Browser-local persistence using `localStorage`.
- Reset-to-seed-data action.
- Visible prototype and sample-data disclosures.

## Run checks

```bash
node --check tests/prototype.js
node tests/prototype.js
```

The checks validate script syntax, required controls, unique IDs and core demo-safety disclosures. They are static smoke checks, not end-to-end browser tests.

## Product thesis

Small and medium-sized businesses may have fragmented IT context across device inventories, support channels, identity and endpoint tools, spreadsheets and external providers. NEXORA's hypothesis is that a connected workspace can make asset ownership and incident work easier to understand and coordinate. This hypothesis must be validated with customers; it is not yet a proven market gap.

## Initial target segment

Start with German SMEs of roughly 20–250 employees that have a small IT team or outsourced IT support and use Microsoft 365 / Windows. Treat managed service providers (MSPs) as a potential second segment. These are discovery hypotheses, not a confirmed ideal customer profile.

## Proposed MVP boundary

**Build first:** asset inventory, incident intake and tracking, relationships between incidents and assets, role-aware work queues, an AI-assisted incident summary / suggested next steps, and audit history.

**Do not build first:** endpoint agents, antivirus, autonomous remediation, full network monitoring, a complete SIEM, ERP replacement, broad compliance certification or dozens of integrations. These materially increase security, reliability and support obligations.

## Suggested production architecture

See [`docs/architecture.md`](docs/architecture.md). A likely direction is:

- Web: Next.js / React + TypeScript.
- API: Python FastAPI with versioned OpenAPI contracts.
- Data: PostgreSQL with tenant-scoped records and migrations.
- Identity: managed OIDC / SSO, MFA and server-enforced RBAC.
- Background work: queue + workers for connectors, imports and notifications.
- AI: provider abstraction, tenant-authorised retrieval, structured outputs, prompt-injection defenses, evaluations and human approval for consequential actions.
- Integrations: Microsoft Graph and other documented APIs, starting with least-privilege read-only scopes.
- Operations: EU hosting options, encryption, secrets management, backups, restore tests, monitoring and incident response.

## Security and privacy warning

The prototype stores its demo state in browser `localStorage`, which is not encrypted by this application and is not suitable for real employee, customer, credential, incident or infrastructure data. Do not use it as a production service. A production system requires a security review, privacy assessment, tenant isolation tests, access controls, secure token handling, logging, retention controls, backup/restore procedures and legal review before customer data is processed.

## Repository map

```text
nexora-ai/
├── README.md
├── index.html
├── docs/
│   ├── architecture.md
│   ├── customer-discovery.md
│   ├── data-model.md
│   ├── product-requirements.md
│   ├── security-threat-model.md
│   └── validation-and-launch.md
└── tests/
    └── prototype.js
```

## Near-term success criteria

1. Complete 15–20 discovery interviews with SME decision-makers and IT providers.
2. Identify one repeated, costly workflow with a clear buyer and measurable baseline.
3. Secure three pilot-design partners (not merely people who say the idea sounds interesting).
4. Test a clickable workflow with realistic tasks and observe users without coaching.
5. Agree on a measurable pilot outcome, data boundary and willingness-to-pay signal before building integrations.

## Status

**Prototype v0.3 — demo-ready only; not production-ready.** The CI badge reports whether the automated checks pass. Passing CI confirms only the tested demo behaviors; it is not a security review or production-readiness approval. Production identity, trusted tenant membership, real AI, live telemetry, integrations, backups and security validation remain unimplemented.
