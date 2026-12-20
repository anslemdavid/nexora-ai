# Initial Data Model

Conceptual entities for the production backend. The browser prototype does not implement this schema.

## Core entities

### Tenant
- `id` UUID primary key
- `name`
- `created_at`, `updated_at`
- `status`

### User / Membership
- `users`: identity-provider subject, display name, email (only if required), timestamps
- `memberships`: `tenant_id`, `user_id`, role, state, created_at
- Unique constraint on (`tenant_id`, `user_id`)

### Asset
- `id` UUID
- `tenant_id` UUID
- `asset_tag` (unique per tenant)
- `name`, `asset_type`, `manufacturer`, `model`, `serial_number` (minimise / protect where needed)
- `assigned_user_id`, `department`, `location`
- `lifecycle_status`, `warranty_end`, `purchase_date`
- `source_connector_id`, `external_id`, `observed_at`, `last_verified_at`
- `created_at`, `updated_at`, `version`

### Incident
- `id` UUID
- `tenant_id` UUID
- `ticket_key` (unique per tenant)
- `title`, `description` (with retention and redaction rules)
- `priority`, `status`, `category`
- `requester_user_id`, `assignee_user_id`
- `affected_asset_id` nullable
- `opened_at`, `updated_at`, `resolved_at`, `next_update_at`

### IncidentEvent
- `id`, `tenant_id`, `incident_id`, `actor_id`
- `event_type`, `from_value`, `to_value`, `note`, `created_at`

### Connector / SyncRun
- connector configuration and consent metadata (not raw secrets)
- sync run status, start/end, cursor, records read/changed, error code
- encrypted tokens stored separately in a secrets vault

### AuditEvent
- `id`, `tenant_id`, `actor_type`, `actor_id`, `action`, `resource_type`, `resource_id`
- timestamp, request ID, redacted metadata, outcome
- append-only; access tightly restricted

### AIRecommendation
- `id`, `tenant_id`, `incident_id`, `model_provider`, `model_version`, `prompt_version`
- source record references, structured recommendation, confidence / uncertainty notes
- reviewer, approval status, action outcome, timestamps
- avoid storing unnecessary raw prompts or sensitive data

## Constraints and indexes

- Every tenant-owned table includes `tenant_id NOT NULL`.
- Unique (`tenant_id`, `asset_tag`) and (`tenant_id`, `ticket_key`).
- Index (`tenant_id`, `status`, `updated_at`) for incident queues.
- Index (`tenant_id`, `assigned_user_id`) for asset ownership.
- Foreign keys include tenant consistency checks where practical.
- Use optimistic concurrency (`version`) for concurrent edits.
- Soft delete only where justified; define retention and hard-delete workflows.
