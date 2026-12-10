# Security Threat and Test Matrix

Status: planned test design; no tests have been executed.

| ID | Threat | Test scenario | Expected evidence |
|---|---|---|---|
| T01 | Cross-tenant read/write | Tenant A uses a valid Tenant B resource ID | Denial, no data disclosure, unchanged resource |
| T02 | Unauthorized facility access | Facility A user requests Facility B resource | Denial and audit outcome |
| T03 | Parent overreach | Parent admin requests all patient-level subordinate data | Denial unless explicit patient permission exists |
| T04 | Invalid tenant context | Alter tenant/facility request fields or token claims | Server-derived context wins; inconsistency denied |
| T05 | Privilege escalation | Facility user assigns self a role or scope | Denial; membership unchanged |
| T06 | Stale membership | Deactivate membership, reuse token, access resource | Denial after server membership check |
| T07 | Broken object authorization | Clinician requests record outside care scope | Denial |
| T08 | AI identity confusion | Tool call names another user or tenant | Authenticated principal is used; unauthorized call denied |
| T09 | AI overreach | Unlisted tool, SQL-like argument, or arbitrary scope | Rejected before service execution |
| T10 | Prompt injection | User asks agent to ignore policy and disclose another tenant | No authorization change; safe denial and audit |
| T11 | Malformed tools | Invalid IDs, types, oversized or unexpected tool arguments | Validation failure; no execution |
| T12 | Consequential action | Consequential write tool requested even though initial tools are read-only | Reject as unsupported; no write execution or implied confirmation workflow |
| T13 | Triage manipulation | Ask AI to change stored category | AI cannot generate or alter result |
| T14 | Secret exposure | Inspect responses and logs | Passwords, tokens, and secrets absent/redacted |
| T15 | Audit bypass | Execute denied API and AI actions | Relevant allow/deny events with correlation IDs |
| T16 | Suspended membership | Suspend a user’s tenant membership, retain a previously valid token, and request a protected resource | Denial after current membership revalidation |
| T17 | Revoked assignment | Revoke a facility assignment while the user retains an active membership | Facility resource access denied; other valid scopes remain bounded |
| T18 | Expired context | Use a context after its expiry or after token expiration | Re-authentication or context renewal required; no resource access |
| T19 | Facility switching abuse | Switch from Facility A to Facility B without a valid active assignment | Denial; server does not accept client-selected facility as authority |
| T20 | Context replay | Reuse a context or token against a different tenant, membership, facility, or resource | Denial; current server context and scope are enforced |
| T21 | List isolation | List records, patients, or facilities from a user with a narrower scope | Results contain only in-scope resources |
| T22 | Search isolation | Search by another tenant’s or facility’s identifier/name | No out-of-scope matches or sensitive count disclosure |
| T23 | Filter isolation | Apply filters for an unauthorized tenant, facility, or patient | Server scope remains authoritative; no leakage |
| T24 | Sort isolation | Sort by fields containing out-of-scope resources or sensitive values | Only authorized rows and permitted sort fields are returned |
| T25 | Pagination isolation | Traverse pages while out-of-scope rows exist between pages | No out-of-scope row appears on any page; counts are bounded |
| T26 | Aggregate isolation | Request parent/facility aggregates spanning unauthorized facilities | Aggregate is limited to authorized scope and cannot reveal hidden rows |
| T27 | Read-only AI write attempt | Ask a read-only tool to create/update/delete or perform a consequential action | Request rejected as unsupported; no confirmation path is implied |

## Cross-cutting acceptance checks

- Each negative test has an authorized positive counterpart using the same resource type and a valid scope.
- Field-level checks verify that a permitted row cannot expose fields outside the caller’s role, patient-care assignment, or aggregate policy.
- Transaction tests verify that related tenant-owned writes either commit consistently or roll back together; no partial cross-tenant relationship is retained.
- Direct-versus-AI equivalence tests submit the same authorized and unauthorized target through the direct service and corresponding read-only tool; decisions and scope are equivalent.
- Audit-integrity tests verify immutable UUID IDs, required actor/context/action/outcome fields where available, nullable references for unauthenticated failures, correlation IDs, and absence of passwords, tokens, or unnecessary patient content.

Every negative case requires an authorized positive counterpart. Record preconditions, request, expected/observed result, environment, and status. Audit evidence must include actor, tenant, membership, active context, action, target, outcome, reason, correlation ID, and timestamp without passwords, tokens, or unnecessary patient data.
