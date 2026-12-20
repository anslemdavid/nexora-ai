# Security & Privacy Threat Model (Initial)

## Scope

This document is a starting point for design review, not a security certification or completed penetration test. The current prototype is local-only and must not be used with real business data.

## Assets to protect

- Customer identity and tenant membership.
- Device inventory and employee association.
- Incident descriptions, attachments and support history.
- Connector credentials and OAuth refresh tokens.
- AI prompts, retrieved context and generated recommendations.
- Audit records, backups and billing metadata.

## Trust boundaries

1. Browser to application API.
2. Tenant A to Tenant B.
3. Application services to database / object storage.
4. Connector workers to third-party APIs.
5. Customer content to AI model provider.
6. Administrators and support personnel to customer data.

## Principal threats and mitigations

| Threat | Required controls |
|---|---|
| Cross-tenant data exposure | Server-side tenant scoping, database row-level controls where suitable, automated isolation tests, no client-trusted tenant IDs. |
| Account takeover | OIDC, MFA, secure cookies, session revocation, rate limits, anomaly monitoring. |
| Excessive privileges | RBAC, least privilege, time-bound admin access, periodic access review. |
| OAuth token theft | Server-side encrypted vault, narrow scopes, rotation/revocation, never log tokens. |
| Prompt injection in tickets or files | Treat content as untrusted data, isolate instructions, tool allowlists, no direct execution, human approval. |
| AI hallucination | Evidence references, structured output validation, uncertainty labels, evaluation set, human review. |
| Unsafe automated remediation | Read-only first; explicit approval and policy checks for every write action; rollback where possible. |
| Data leakage through logs | Redaction, field allowlists, restricted log access and retention limits. |
| Malicious file / CSV import | File size and type limits, parser hardening, formula-injection-safe exports, malware scanning for uploads. |
| Data loss / ransomware | Encrypted backups, separate credentials, restore drills, retention and deletion procedures. |
| Dependency compromise | Lockfiles, dependency scanning, signed releases where feasible, patch process. |
| Availability abuse | Rate limiting, quotas, circuit breakers, queue limits and incident runbooks. |

## Privacy controls to design

- Define controller / processor roles and execute required agreements before processing customer data.
- Establish lawful basis and purpose limitation with the customer; minimise personal data.
- Document data categories, retention, deletion, access and subprocessors.
- Provide data subject request support where applicable.
- Assess international transfers and model-provider data handling.
- Conduct a DPIA screening and complete a DPIA if legally required.
- Do not claim GDPR compliance merely because hosting is in the EU.

## Prototype warning

The current static prototype uses `localStorage`, has no authentication and has no encryption or tenant isolation. It is not safe for confidential data. Sample records are fictional.
