# Initial API and Simulated Triage Specification

Status: proposed contract; endpoints are not implemented.

Authentication uses a short-lived access token plus a rotated, server-revocable refresh token. The access token is an authentication hint, not an authorization snapshot. Each protected request reloads current user status, token revocation state, active membership, organizational/facility assignment, role, and permissions before the centralized policy decision. Refresh tokens expire after seven days of inactivity and 30 days absolutely from family creation; reuse invalidates the family and all associated contexts.

Base path is `/api/v1`; bodies use JSON; protected endpoints require secure token authentication. The server validates the active membership and organizational/facility assignment for every request. `401` means missing/invalid authentication, `403` authenticated but not permitted, `404` may avoid disclosing inaccessible resources, and `422` means invalid field values. Client tenant/facility IDs are validation inputs, never authority.

## Endpoint permission map

`GET /tenants` requires `tenant.read`; organization routes require `organization.read` or `organization.manage`; facility routes require `facility.read` or `facility.manage`; patient routes require `patient.read` or `patient.manage` within patient/account scope; record routes require the corresponding `record.read`, `record.create`, or `record.update`; `POST /triage` requires `triage.execute`; `GET /triage/{id}` requires `triage.read`; `/aggregates` requires `aggregate.read`; membership routes require `user.manage`; assignment routes require `assignment.manage`; membership-role routes require `role.assign` plus a role-ceiling check; `/audit-events` requires `audit.read`; and `/ai/tool-calls` requires `ai.tool.use` plus the underlying tool permission and target-resource policy. Every endpoint also requires an active server-validated membership and assignment where the target is scoped.

## Authentication lifecycle

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/login` | Verify credentials and return short-lived access token plus refresh token |
| POST | `/auth/refresh` | Rotate a valid refresh token and issue a new access token |
| POST | `/auth/logout` | Revoke the presented refresh-token family/session |
| POST | `/auth/revoke` | Authorized security operation to revoke a token/session; never client-selected tenant authority |
| GET | `/auth/me` | Return current account and memberships, not authorization claims supplied by the client |
| GET | `/auth/contexts` | List currently active memberships and assignments available to the account |
| POST | `/auth/contexts/activate` | Select a membership/assignment; server validates it and returns a context-bound session reference |

Protected requests revalidate current account status, token/session state, selected membership, assignment, role, and permissions. A submitted tenant or facility ID cannot activate a context.

The activation response returns `{ "active_context_id": "...", "expires_at": "..." }`. The client transmits it in a dedicated `X-Active-Context` header on protected requests; it is bound server-side to the authenticated access-token session, user, membership, assignment, and token family. It is an identifier for lookup only, never authorization evidence. Switching calls activation for another currently active assignment and invalidates the prior context for that session. Refresh rotates the refresh token and revalidates the context; revoked, expired, or replayed contexts fail before normal token expiry. Logout revokes the session/token family and context. Multiple concurrent sessions have separate context and refresh-token-family state; reuse of any rotated refresh token revokes that family and all its contexts.

## Provisioning boundary

Initial tenants, organizations, facilities, roles, permissions, and demonstration users are provisioned through controlled seed data and administrative setup documentation, not public self-service endpoints. Runtime API operations are limited to approved management: platform/parent administrators may create or update organizations and facilities within their scope; facility administrators may manage users, memberships, assignments, and bounded role assignments within their facility; patients and clinical users cannot provision tenants or roles.

| Method | Endpoint | Authorization |
|---|---|---|
| GET | `/tenants` | `tenant.read` within memberships |
| GET | `/organizations` | Authorized organization scope |
| GET | `/facilities` | Assigned facility or parent-authority scope |
| GET/POST/PATCH | `/patients`, `/patients/{id}` | Synthetic patient management within approved role and assignment scope |
| GET/POST/PATCH | `/memberships`, `/memberships/{id}` | Membership administration within approved tenant/organization scope |
| GET/POST/PATCH | `/assignments`, `/assignments/{id}` | Organizational/facility assignment administration within caller’s scope |
| GET/POST | `/membership-roles`, `/membership-roles/{id}` | Role assignment only with `role.assign` and role-ceiling checks |
| GET/POST/PATCH | `/records`, `/records/{id}` | Record action plus tenant/facility/resource scope |
| POST/GET | `/triage`, `/triage/{id}` | Triage action plus linked-record scope |
| GET | `/aggregates` | `aggregate.read` within organization scope |
| POST | `/ai/tool-calls` | Small retrieval/explanation allow-list plus full backend policy re-check; no triage classification or write tool |
| GET | `/audit-events` | `audit.read` within administrative scope |

## AI tool-call contract

Request: `{ "tool_name": "get_authorized_record", "arguments": { "record_id": "..." } }`. The authenticated API session supplies the user and active context; those values are not accepted from tool arguments. The backend checks the tool allow-list, argument schema, current membership/assignment/role, resource scope, and policy before invoking the application service.

Success response: `{ "tool_name": "...", "status": "authorized", "data": { "...": "..." }, "correlation_id": "..." }`. Denied or invalid calls return a non-disclosing error such as `{ "status": "denied", "code": "TOOL_NOT_AUTHORIZED", "correlation_id": "..." }` with HTTP `403`, or HTTP `422` for invalid arguments. The model cannot supply SQL, tenant authority, facility authority, or triage classification.

## Tool catalog

| Tool | Arguments | Permission and scope |
|---|---|---|
| `get_my_records` | optional `patient_id` constrained to authenticated patient | `record.read`; own patient scope only |
| `get_authorized_record` | required `record_id` | `record.read`; active tenant, facility, and patient-care scope |
| `explain_stored_triage` | required `assessment_id` | `triage.read`; same patient/record scope; returns stored facts only |
| `list_authorized_facilities` | optional organization filter | `facility.read`; active organization/parent scope |
| `get_authorized_aggregate` | `facility_id`/organization scope, metric enum, bounded date range | `aggregate.read`; only active organization/facility scope, no patient-level data |

The backend validates argument types, resource existence without cross-scope disclosure, current membership/assignment/role status, permission, and tenant consistency for every tool. The mock adapter cannot call repositories directly.

Every tool invocation additionally requires `ai.tool.use`; that permission supplements and never replaces the underlying permission (`record.read`, `triage.read`, `facility.read`, or `aggregate.read`). `get_my_records` is patient-facing and is limited to the authenticated patient account; clinicians and nurses use `get_authorized_record` only after patient-care authorization.

## Triage fields and rules

Synthetic fields: `patient_id`; `age_years` integer 0–120; `temperature_c` number 30.0–45.0; `heart_rate_bpm` integer 20–250; `respiratory_rate_bpm` integer 5–80; `consciousness` enum `alert|confused|unresponsive`; and `symptom_severity` integer 0–10. `rule_version` is selected by the server and is not accepted as a client authority input.

`age_years` is collected to exercise typed synthetic healthcare input, boundary validation, persistence, and future rule-version evolution. It is deliberately not used by the initial classification rules; this prevents an unapproved age-based assumption from being presented as a clinical criterion. It may be removed from a later rule version only through a documented schema/version decision.

The following thresholds are synthetic demonstration rules requiring approval, not clinical standards: High if consciousness is `unresponsive`, temperature >= 40.0, heart rate >= 150, respiratory rate >= 35, or severity >= 9. Medium if consciousness is `confused`, temperature >= 38.5, heart rate 120–149, respiratory rate 25–34, or severity 5–8. Low otherwise. High takes precedence over Medium. Boundary values are inclusive as written; values immediately below each threshold remain in the lower applicable category. Invalid input receives no category and is rejected.

The service requires a tenant-scoped `patient_id`; `record_id` is optional, but if supplied it must belong to the same patient, facility, and tenant. It persists the validated input snapshot, category, server-selected rule version, timestamp, tenant, patient, and optional record reference. Rule versions are immutable, retained historically, and selected by the server from approved configuration; changing rules creates a new version. Same valid inputs and server-selected rule version produce the same output. Categories are simulated software outputs—not diagnoses, validated triage, urgency determinations, or treatment advice, and must never be used for real-patient decisions. AI may explain a stored result but cannot generate or alter it.

Patient accounts, where enabled, link one user account to one tenant patient through an explicit account-patient relationship. Each patient belongs to exactly one facility; cross-facility transfer is outside the prototype. A patient may read only their own permitted records and assessments. Clinicians and nurses require an active `patient_care_assignment` bounded by their active facility assignment and the patient’s facility; they receive only the fields permitted by their role. Patient identity and demographic fields may be read for an authorized target; sensitive synthetic clinical fields and updates require the specific record permission. Assignment expiry immediately removes patient-level access.
