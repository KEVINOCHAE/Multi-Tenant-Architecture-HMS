# Design Revision Change Log

Status: documentation only; no implementation or tests are claimed.

This log records completed documentation corrections in this revision. It does not record completed implementation milestones.

| Correction | Reason |
|---|---|
| Made `ORGANIZATIONAL_ASSIGNMENT` the sole scope source | Removes duplicated facility/organization scope between memberships and roles |
| Added composite tenant constraints and scoped uniqueness | Prevents cross-tenant relationships and duplicate tenant-local references |
| Required patient on every triage assessment; made record optional | Matches the approved triage workflow while allowing pre-record assessment |
| Defined null facility scope | Distinguishes organization-level aggregate access from facility/patient access |
| Added canonical patient-care assignments | Makes clinician/nurse resource scope enforceable |
| Added lifecycle and audit rules | Defines context expiry, replay protection, nullable audit references, and retention |
| Mapped endpoints to permissions and role ceilings | Prevents self-escalation and ambiguous administration authority |
| Documented five read-only AI tools | Keeps the initial AI boundary narrow and testable |
| Removed appointments/consultations from implementation scope | No direct thesis requirement justifies their inclusion in the focused prototype |
| Added field-level and collection-isolation tests | Prevents leakage through fields, lists, searches, pagination, and aggregates |
| Reconciled FR/NFR/T01–T27 traceability | Makes evaluation evidence auditable and avoids missing references |
| Removed sharing grants from the active ERD | Keeps explicit sharing outside the approved initial prototype |
| Added seed-data versus runtime-management boundary | Prevents ambiguous tenant and role provisioning scope |
| Removed AI confirmation from the request schema | Keeps the initial tool set strictly read-only |
| Made server-side triage version selection explicit | Prevents arbitrary client rule selection and preserves historical reproducibility |
| Added direct-versus-AI equivalence, transaction, field-level, and audit-integrity checks | Strengthens evidence for the approved security objectives |
| Removed direct membership-to-role ERD edge and corrected hierarchy cardinality | Makes organizational assignment the sole role-scope path and permits multiple child organizations |
| Removed sharing from the active ERD and policy model | Makes initial cross-tenant sharing denial explicit |
| Added authoritative permission catalogue | Prevents identifier drift across API, roles, AI tools, and main design |
| Defined active-context header binding, switching, replay, and concurrent-session behavior | Makes context lifecycle enforceable and testable |
| Added PostgreSQL partial unique-index strategy for nullable facilities | Distinguishes active organization-level and facility-level assignments from history |
