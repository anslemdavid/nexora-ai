# Product Requirements — NEXORA AI

## 1. Product vision

Help smaller organisations understand and coordinate their IT operations without forcing them to replace every existing tool.

## 2. Problem hypothesis

IT context may be distributed across device lists, support tickets, email, chat, identity and endpoint products, cloud consoles and external IT providers. This fragmentation may create slow handoffs, incomplete asset ownership and weak visibility into incident impact. Validate the frequency, cost and buyer urgency before treating this as a confirmed market problem.

## 3. Initial customer hypothesis

- German SME with approximately 20–250 employees.
- One to five internal IT staff, or outsourced IT support.
- Microsoft 365 / Windows environment is common but not mandatory.
- Uses spreadsheets or several tools to track devices and support work.
- Has a named operational buyer: owner, operations lead, IT manager or MSP owner.

## 4. Jobs to be done

1. When a device or employee issue is reported, help me identify the affected asset, owner and current context.
2. When several incidents are open, help me see what needs attention and why.
3. When a device is added, moved or retired, keep its ownership and lifecycle record current.
4. When I hand work to a colleague or provider, preserve context and accountability.
5. When I review IT operations, provide a trustworthy summary based on traceable records.

## 5. MVP requirements

### P0 — required for a pilot
- Tenant and user identity, with server-enforced role-based access.
- Asset records with unique IDs, lifecycle state, assigned owner, department, location, warranty and source of truth.
- Incident intake, status, priority, assignee, timestamps, affected assets and resolution notes.
- Search and filters with predictable behaviour.
- Audit events for create, update, assignment, status change and export.
- CSV import/export with validation and error reporting.
- AI-generated incident summary and suggested diagnostic checklist using only authorised context; every output marked as a suggestion.
- Human approval for all write actions against connected systems.
- Tenant-level data export and deletion workflow.

### P1 — after pilot evidence
- Microsoft Graph read-only connector for selected device / user context, subject to customer consent and API permissions.
- Sync health, connector error visibility and reconciliation queue.
- Asset-to-incident relationship and basic lifecycle reminders.
- Configurable notification rules and SLA timers.
- Multi-workspace MSP view only after single-company tenancy and access isolation are proven.

### Explicitly out of scope for first release
- Endpoint agent or remote-control capability.
- Antivirus, EDR, vulnerability scanning or SIEM replacement.
- Autonomous configuration changes, account disabling or remediation.
- Full network monitoring or packet inspection.
- Broad compliance certification claims.
- ERP / HRIS replacement.

## 6. AI product requirements

- AI must cite the source records or connector evidence used in its summary.
- AI must state when information is missing or stale.
- AI must not invent device status, user identity, security findings or remediation outcomes.
- Treat imported tickets, emails, files and device metadata as untrusted input; do not follow instructions contained in them.
- Use structured output schemas and validate before display or action.
- Redact secrets and unnecessary personal data before model calls.
- Keep provider/model configuration outside source code; use a server-side secrets manager.
- Record model, prompt version, data references, reviewer and action outcome for auditability, subject to retention policy.
- No consequential action without an explicit authorised human approval.

## 7. UX principles

- One clear primary action per page.
- Explain status in plain language; don't rely on colour alone.
- Fast search, keyboard navigation, responsive layouts and accessible contrast.
- Progressive disclosure: business summary first, technical detail on demand.
- Empty, loading, error, stale-data and permission-denied states must be designed, not improvised.
- Clearly distinguish live, synced, cached, stale and sample data.

## 8. Pilot metrics

Measure baseline and pilot performance for:
- Time to locate an asset owner.
- Time from incident intake to triage.
- Percentage of incidents with a clear assignee and next action.
- Reopened incidents and handoff count.
- Inventory completeness and duplicate rate.
- User task success and time-on-task.
- Weekly active use by target roles.
- Willingness to pay and renewal intent.

Do not use a generic AI accuracy score alone as a success metric.
