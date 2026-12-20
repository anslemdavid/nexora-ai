# Reference Architecture — Production Direction

This is a proposed architecture, not implemented in the current static prototype.

## High-level components

```text
Browser / Mobile Web
        |
     Web App
        |
 API Gateway / FastAPI ------------------- Identity Provider (OIDC / MFA)
        |
  Tenant-aware application services
   |       |        |          |
 Assets  Incidents  Audit   AI orchestration
   |       |        |          |
       PostgreSQL   |      Retrieval / policy checks
        |           |          |
  Object storage   Event log   Model provider adapter
        |
 Background job queue / workers
        |
 Connector framework (Microsoft Graph first; later approved APIs)
```

## Service boundaries

- **Identity & tenancy:** tenant membership, roles, permissions and session lifecycle.
- **Asset service:** device and software inventory, lifecycle, owner, source and sync provenance.
- **Incident service:** intake, assignment, priority, status, affected assets and resolution.
- **Connector service:** OAuth consent, token lifecycle, sync cursors, rate limits, retries and dead-letter handling.
- **AI orchestration:** context selection, redaction, prompt construction, schema validation, evaluation and approval workflow.
- **Audit service:** append-only record of user and system actions.

## Data principles

- Every customer-owned row has a tenant identifier.
- Enforce tenant scope in application queries and database policy where supported; never rely only on UI filtering.
- Use stable internal IDs and external connector IDs separately.
- Record `source`, `observed_at`, `synced_at` and `last_verified_at` so stale data is visible.
- Use migrations and explicit constraints; avoid implicit schema changes.
- Separate personal data from operational metadata where feasible and minimise collection.

## Integration principles

- Begin with read-only scopes and a narrow, documented use case.
- Obtain tenant admin consent and explain exactly what is read.
- Store refresh tokens encrypted in a managed secret/token vault; never in browser storage or logs.
- Implement pagination, delta sync, throttling, retry with backoff and connector health reporting.
- Preserve source links and timestamps. Do not silently overwrite conflicting records.
- Provide disconnect, revoke, delete and resync workflows.

## Reliability and operations

- Health endpoints, structured logs, metrics and distributed tracing.
- Background jobs are idempotent and safe to retry.
- Rate-limit public endpoints and protect expensive AI operations.
- Backups are encrypted; restore drills are performed and documented.
- Define RPO/RTO with pilot customers before promising availability.
- Separate development, staging and production environments.

## Deployment approach

Use a managed EU-region cloud environment where commercially and legally appropriate. Confirm data residency, subprocessors, transfer mechanisms and customer contractual requirements with qualified counsel. EU hosting alone does not automatically make a service GDPR-compliant.
