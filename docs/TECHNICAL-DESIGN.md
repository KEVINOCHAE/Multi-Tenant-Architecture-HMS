# Secure Multi-Tenant AI-Assisted Healthcare Management System

## Pre-development technical design

Status: design proposal for owner review. No application implementation or testing is claimed by this document.

## 1. Source and design basis

The approved thesis proposal is the primary source for this design. The relevant source material is principally Chapters 1 and 3, including the requirements tables, architecture description, authorization model, triage model, prototype components, and evaluation plan. The design also follows the root `AGENTS.md` instructions.

The thesis contribution is architectural and software-engineering focused: demonstrate secure multi-tenancy, hierarchical organizational authorization, protected REST services, tenant-aware persistence, controlled AI-agent tools, and a deterministic simulated triage workflow. It does not claim a clinically validated model, autonomous diagnosis, production readiness, regulatory certification, or exhaustive security assurance.

## 2. Thesis-derived research objectives and questions

### Objectives

1. Identify functional, architectural, and security requirements for a shared healthcare application serving independent tenants and facilities in a hierarchy.
2. Design a secure multi-tenant architecture combining trusted tenant-context resolution, hierarchical organizational scope, role permissions, and tenant-aware data access.
3. Implement a focused prototype with protected REST services and a bounded AI-agent interface whose tool calls are independently authorized by application services.
4. Integrate a deterministic simulated triage workflow using synthetic inputs.
5. Evaluate functional correctness, tenant isolation, hierarchical authorization, AI-tool security, auditability, selected performance, and reliability.

### Research questions

1. What functional, architectural, and security requirements arise in this shared hierarchical multi-tenant setting?
2. How can tenant isolation and hierarchical role-based authorization be enforced across API requests, application services, and tenant-owned data?
3. How can AI-agent tools preserve authenticated identity, tenant context, organizational scope, and permissions?
4. To what extent does the implemented prototype satisfy the specified functional, isolation, authorization, agent-security, and operational criteria?

## 3. Requirements

The following are thesis-derived requirements, not evidence of implementation.

### Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Manage healthcare organizations in a shared application. |
| FR2 | Restrict tenant-owned data to the authenticated user’s authorized tenant context. |
| FR3 | Expose versioned REST/JSON endpoints with appropriate methods and status codes. |
| FR4 | Create, retrieve, and manage the minimum synthetic healthcare records needed for evaluation. |
| FR5 | Validate inputs for the simulated triage component. |
| FR6 | Apply predefined rules and return Low, Medium, or High simulated risk. |
| FR7 | Handle malformed, unauthenticated, unauthorized, and unavailable requests consistently. |
| FR8 | Persist and authorize retrieval of triage assessments. |
| FR9 | Enforce role permissions together with tenant, parent-organization, and facility scope. |
| FR10 | Expose allow-listed AI tools and independently validate each invocation. |
| FR11 | Record relevant agent operations and authorization outcomes. |

### Non-functional requirements

The authoritative NFR catalogue is defined here:

| ID | Requirement |
|---|---|
| NFR1 | Security: authentication, authorization, input validation, and protected resource access. |
| NFR2 | Tenant isolation: data operations prevent unauthorized cross-tenant access. |
| NFR3 | Performance: representative API response times are measured under documented conditions. |
| NFR4 | Reliability: valid requests behave consistently and invalid requests are handled appropriately. |
| NFR5 | Maintainability: modular responsibilities support testing and future modification. |
| NFR6 | Scalability: the architecture supports multiple tenants in a shared environment; broader claims require evidence. |
| NFR7 | Usability: basic consistency may be assessed only if the minimal interface and procedure are included. |
| NFR8 | Data integrity: keys, constraints, transactions, and relationships preserve consistency. |
| NFR9 | Interoperability: implemented operations use versioned HTTP/JSON communication. |
| NFR10 | Agent security: tools are narrowly scoped and independently authorized; no AI bypasses permissions. |
| NFR11 | Auditability: relevant access and tool decisions are traceable without unnecessary sensitive data. |

These are thesis-derived quality requirements. Measurements must be documented; no numerical performance target is claimed until specified before testing.

### Scope boundary

Core scope is limited to the research components. Pharmacy, laboratory, radiology, blood bank, procurement/inventory, payroll/HR, full accounting/payment processing, production telemedicine, and broad external integrations are outside the minimum prototype. Any extra module must be separately justified and reported, not treated as a research requirement.

## 4. Proposed architecture

Use a modular monolith implemented with Python/Flask, PostgreSQL, a minimal React interface, versioned REST/JSON APIs, Pytest, and Postman. This retains the thesis-specified Flask stack. FastAPI was considered during design refinement but is not selected because changing the approved thesis stack without a documented amendment would be inappropriate.

Use these boundaries:

1. **Presentation/API layer** — versioned REST endpoints, JSON validation, error responses, and authentication middleware.
2. **Identity and security context** — authenticates user accounts; resolves the selected active tenant membership and its organizational/facility assignments and roles; and creates a server-trusted context containing the user identity, membership, tenant, organization, facility, permissions, and context expiry. A user account may have multiple tenant memberships, and a membership may have multiple facility or organizational assignments. The client may request a context, but the server validates that it is active and authorized for every operation.
3. **Policy enforcement layer** — one reusable authorization service used by direct API routes and AI tools. It evaluates the principal, action, target resource, and scope. Cross-tenant sharing is denied in the initial prototype; referral/sharing is a future extension requiring a separate design.
4. **Application services** — tenant/organization administration, user and role management, synthetic record service, triage service, and audit service.
5. **AI orchestration adapter** — deterministic mock adapter for the initial prototype; interprets supported requests and proposes only allow-listed tool calls. It never accesses the database or makes authorization decisions.
6. **Persistence layer** — PostgreSQL repositories whose queries always carry validated scope conditions and whose relationships enforce tenant consistency.
7. **Operational boundary** — configuration from environment variables, secret-free logs, migrations, backups/monitoring as needed for reproducibility.

Both direct requests and AI-proposed tool calls must converge on the same application-service and policy-enforcement path:

```text
Client or AI agent -> authenticated API/session context -> policy decision
                  -> validated application service -> tenant-scoped repository
                  -> audit event -> response
```

Authentication design: passwords will be stored only as Argon2id hashes with per-password salts and a configurable work factor. A short-lived signed access token will expire after 15 minutes and contain only a user identifier, token identifier, issued-at time, expiry, and authentication version; it will not be trusted as the source of current tenant or facility permissions. A refresh token will be opaque, single-use, stored hashed server-side, rotated on use, expire after 7 days of inactivity, and have an absolute maximum lifetime of 30 days from family creation. Refresh-token reuse, logout, password change, account suspension, or administrative revocation invalidates the relevant token family and its sessions/contexts. Every protected request revalidates user status, token revocation state, active membership, active organizational/facility assignment, assigned role, and permission against PostgreSQL before policy evaluation. Context switching requires a currently active membership/assignment; an old context cannot be reused for the new scope. The React interface remains minimal and is not a security boundary.

## 5. Organizational and tenant model

The model separates the **tenant boundary** from an organization’s internal hierarchy.

```text
Shared platform
├── Public tenant: Parent Health Authority
│   ├── Facility A
│   └── Facility B
├── Private tenant: Private Hospital X
│   └── optional facilities
└── Private tenant: Private Clinic Y
```

- A private healthcare organization is an independent tenant. It has no inherited relationship to the public hierarchy or another private tenant.
- A public authority tenant owns its parent organization and subordinate facilities. Parent-level access is explicit and does not imply unrestricted patient-record access.
- Facility users receive facility-scoped memberships. A facility cannot access another facility’s records merely because both are under the same parent authority.
- A parent-authority assignment with `facility_id IS NULL` is organization-level scope. It permits reading and managing subordinate-facility metadata through `facility.read`/`facility.manage`, and approved aggregates through `aggregate.read`; it does not permit patient, healthcare-record, or triage access. The facility-management operation is explicitly bounded to facility metadata and cannot change a facility’s tenant, parent organization, memberships, care assignments, or clinical data.
- Cross-tenant sharing is denied. No sharing-grant entity, endpoint, or workflow is part of the initial prototype. Referral/sharing functionality is a future extension requiring a separate approved design.

## 6. Proposed database entities and relationships

The following extends the thesis’s core entities with the minimum explicit structures needed to represent hierarchy and authorization. Items marked recommendation are technical design choices, not additional thesis claims.

- `tenants`: independent tenant boundary; type (`public_authority` or `private`), status, name.
- `organizations`: organization identity within a tenant; parent organization reference where hierarchy is needed.
- `facilities`: subordinate service locations belonging to an organization and tenant.
- `users`: authenticated people; status and credential metadata, never plaintext passwords.
- `memberships`: user-to-tenant membership, active period, and default scope.
- `roles`, `permissions`, `role_permissions`: reusable RBAC definitions.
- `organizational_assignments`: canonical validated organization/facility scope for a membership.
- `membership_roles`: role assignment to an organizational assignment; it does not carry a second organization/facility scope.
- `patient_care_assignments` (technical recommendation): optional assignment of a clinician/nurse membership to a patient/resource scope within one facility.
- `patients`: synthetic patient identity owned by one tenant and exactly one facility in the initial prototype.
- `healthcare_records`: minimal synthetic records, linked to patient, tenant, and facility/organization.
- `triage_assessments`: validated synthetic inputs, category, rule version, timestamp, tenant, and optional record reference.
- `audit_events`: actor, request/correlation ID, action, target type/identifier, tenant/scope, allow/deny outcome, reason code, and timestamp; avoid raw secrets and unnecessary clinical content.

Every tenant-owned table carries `tenant_id` or an enforceable tenant relationship. Composite foreign keys or service-level invariant checks must prevent a triage assessment, record, patient, facility, or membership from being linked across tenants. Resource IDs are never authorization evidence. PostgreSQL Row-Level Security is an optional defense-in-depth recommendation; if used, it must be tested with the actual non-bypass application role and connection lifecycle.

Patients are facility-specific in the initial prototype: each patient has exactly one owning tenant and one facility. A patient cannot move between facilities in place; a future transfer workflow would require a separate design. An account is the identity; a membership is the account’s relationship to one tenant; an organizational/facility assignment limits that membership’s scope; a role grants candidate permissions; and the active security context is the server-validated combination used for one request. Changing the active context never grants permissions beyond the selected membership and assignment.

## 7. Isolation and authorization

The decision model is:

`Permit = authenticated AND valid membership/scope AND permission(action) AND resource-in-scope AND valid arguments`

For each protected operation the backend must:

1. Validate the token/session and load the user from trusted server data.
2. Resolve active tenant membership, organization, facility, role, and permissions server-side.
3. Validate request arguments; treat submitted tenant/facility IDs only as values to check, never as authority.
4. Load the target using both its resource ID and an authorization scope predicate.
5. Apply action-specific rules: create, read, update, delete, aggregate, and administration are separate permissions.
6. Execute only after policy approval, in a transaction where related records are changed.
7. Return non-disclosing errors for inaccessible resources and emit an audit event for relevant decisions.

Illustrative policy: platform administrators have no implied clinical access; parent administrators may administer assigned facilities and view approved aggregates; facility administrators operate within their facility; clinicians/nurses need assigned care scope; patients see only permitted own records; private-tenant users remain within their tenant. Exact role names, permissions, and aggregate rules require approval and a test matrix.

## 8. AI assistant security

The agent is an untrusted orchestration client of the backend, not a principal with independent authority. The initial execution mode is a deterministic mock adapter with fixed request/response fixtures; this keeps evaluation focused on identity propagation, tool allow-listing, authorization, auditability, and error handling rather than model quality or external-provider behavior.

Initial allow-listed read-oriented tools are limited to `get_my_records`, `get_authorized_record`, `explain_stored_triage`, `list_authorized_facilities`, and `get_authorized_aggregate`. No write tool is required for the initial research prototype. The agent must not issue SQL, receive database credentials, select arbitrary tenant/facility scope, change roles, invoke sharing/referral functionality, determine triage classifications, diagnose, prescribe, or alter triage results.

For every tool call, the backend—not the model—validates authenticated user, tenant membership, organization/facility scope, role permission, action, target resource, and argument schema. The tool receives server-derived context; user text cannot override it. Tool output is minimized to the authorized data needed for the response. Prompt-injection, malformed-argument, cross-tenant, expired-membership, and denied-permission cases are test scenarios. Log tool name, actor, scope, target reference, decision, reason, and correlation ID without secrets or unnecessary patient content.

## 9. Simulated triage workflow

1. Accept synthetic structured inputs through the protected API.
2. Validate required fields, types, allowed values, and boundaries.
3. Validate the requester’s tenant and record/facility scope.
4. Pass only validated inputs to a separate deterministic rules module.
5. Apply documented rule precedence and return exactly `Low`, `Medium`, or `High`.
6. Persist the category, rule version, timestamp, tenant, and optional synthetic record reference.
7. Permit authorized retrieval through the API; allow the AI agent only to explain the stored result and rule basis.

Identical valid inputs and rule version must produce identical output. Invalid input is rejected. The agent never generates or modifies the classification. UI/API documentation must state that this is a software demonstration, not diagnosis, clinical triage, or validated medical decision support.

## 10. Methodology and evaluation

The thesis uses Design Science Research: problem/requirements analysis, artefact architecture and database design, iterative prototype development, integration, evaluation, and communication. Iterative cycles are design -> implement -> test -> refine. Evidence must be captured from executed tests, requests/responses, persisted records, logs, and documented environment conditions.

Evaluation categories are functional correctness; positive/negative cross-tenant isolation; parent/facility authorization; RBAC and resource-scope enforcement; AI identity/context propagation and prompt-injection resistance; triage determinism; audit traceability; response-time observations; reliability under defined repeated requests; and maintainability observations. Results must distinguish implemented, partially implemented, tested, and deferred functions.

## 11. Phased roadmap and milestones

### Phase 0 — owner decisions and baseline

Approve this design, final role/permission matrix, minimal record fields, triage input/rules, authentication approach, and whether sharing/RLS/frontend details remain within the documented boundaries. Produce an architecture decision record and traceability matrix before M1.

### Phase 1 — schema and identity foundation

Create the planned schema/entities for tenants, organizations, facilities, users, memberships, canonical organizational assignments, roles, permissions, patient-care assignments, and audit events. Implement secure credential handling and server-derived security context. Test authentication, membership, and invalid-context cases. This remains a planned milestone, not an implementation claim.

### Phase 2 — policy and representative resources

Implement the policy service, tenant-aware repositories, synthetic patients/records, and protected REST endpoints. Test same-tenant access, cross-tenant denial, facility separation, parent administrative scope, and non-disclosing errors.

### Phase 3 — deterministic triage

Document rules and precedence, implement validation/classification/persistence, and add Low/Medium/High, boundary, invalid-input, repeatability, and scope tests.

### Phase 4 — controlled AI tools

Implement the deterministic mock orchestration adapter and small read-only allow-list. Route every call through the existing policy service. Test identity propagation, cross-tenant attempts, prompt injection, malformed arguments, denied tools, audit events, and rejection of unsupported consequential actions.

### Phase 5 — integration and evaluation

Run the complete test matrix, collect reproducible performance/reliability observations, inspect audit traces, document limitations, and update endpoint/schema documentation from what actually exists. Only then prepare thesis evaluation results.

## 12. Decisions, ambiguities, and recommendations

1. **Role and context policy:** approve the exact permissions and confirm that parent-authority organization-level assignments manage subordinate-facility metadata only; the baseline grants aggregate access but denies patient/record access.
2. **Triage rules:** approve the proposed synthetic fields, thresholds, precedence, and rule-versioning scheme. Thresholds are design choices, not clinical criteria from the thesis.
3. **Authentication confirmation:** confirm the proposed Argon2id, 15-minute access token, rotated seven-day refresh-token design, and absolute refresh lifetime below, or specify alternatives.
4. **Performance criteria:** define representative operations, workload, environment, repetitions, and thresholds before measurement; do not invent targets or results.

## 13. HMS module classification and traceability

The thesis describes a comprehensive HMS context, but the research prototype must remain bounded. The following classification preserves that context without implying production-grade clinical coverage:

| HMS module | Classification | Research purpose or boundary |
|---|---|---|
| Tenant, organization, facility management | Core research implementation | Demonstrates hierarchy and tenant isolation |
| Identity, memberships, assignments, RBAC | Core research implementation | Establishes trusted authorization context |
| Synthetic patient and healthcare records | Core research implementation | Provides tenant-owned resources for isolation tests |
| REST API and validation | Core research implementation | Demonstrates protected service boundaries |
| Simulated triage | Core research implementation | Demonstrates deterministic protected workflow |
| Controlled AI assistant | Core research implementation | Demonstrates independently authorized tools |
| Audit logging | Core research implementation | Provides traceability evidence |
| Reporting/administrative summaries | Simplified demonstration | Limited to authorized non-sensitive aggregates |
| Pharmacy, laboratory, radiology, blood bank | Deferred/excluded | Not required for the thesis objectives |
| Procurement, inventory, HR/payroll, full accounting/payments | Deferred/excluded | Not required for the thesis objectives |
| Production telemedicine, interoperability, live integrations | Deferred/excluded | Outside prototype assurance and scope |

### Objective and requirement traceability

| Thesis objective/requirements | Architecture component | API/design operation | Planned test evidence |
|---|---|---|---|
| O1; FR1, FR9 | Tenant/organization management; policy service | `/tenants`, `/organizations`, `/facilities` | T01–T07, T19–T20; authorized/denied role matrix |
| O2; FR2, FR7, NFR1–NFR2 | Identity context; policy service; tenant-aware repositories | All protected routes | T01–T07, T16–T20 |
| O3; FR3, FR10–FR11, NFR9–NFR11 | Flask REST layer; AI adapter; audit service | Authentication lifecycle, protected routes, `/ai/tool-calls`, audit routes | T08–T15, T27; API contract evidence |
| O4; FR5–FR6, FR8 | Deterministic triage service and persistence | `/triage`, `/triage/{id}` | Validation, boundary, precedence, repeatability, and scope cases |
| O5; NFR3–NFR8 | Test harness, audit, operational documentation | Representative API workflows, list/search/filter/sort/pagination/aggregate routes | T16–T26 plus positive counterparts; Pytest/Postman results and documented performance conditions |

All milestone status remains planned until implementation evidence exists.

## 14. Refined supporting design artifacts

The approved Flask/PostgreSQL/React stack and detailed review artifacts are documented separately:

- [Entity-Relationship Diagram](design/ERD.md)
- [Role-Permission-Scope Matrix](design/ROLE-PERMISSION-SCOPE-MATRIX.md)
- [Authoritative Permission Catalogue](design/PERMISSION-CATALOGUE.md)
- [Security Threat and Test Matrix](design/SECURITY-THREAT-TEST-MATRIX.md)
- [API and Triage Specification](design/API-AND-TRIAGE-SPEC.md)
- [Implementation Roadmap](design/IMPLEMENTATION-ROADMAP.md)
- [Requirements and Test Traceability Matrix](TRACEABILITY-MATRIX.md)
- [Design Revision Change Log](CHANGELOG-DESIGN-REVISION.md)
- [Consistency Report](CONSISTENCY-REPORT.md)

These are proposed designs and do not claim implementation or testing.

## 15. Canonical consistency decisions

The following rules are authoritative across the package:

- A `membership` connects one user account to one tenant. An `organizational_assignment` belongs to exactly one membership and is the only source of organization/facility scope. A `membership_role` belongs to exactly one organizational assignment and cannot reference another membership’s assignment.
- A null `facility_id` on an assignment means organization-level scope only. It permits organization metadata and approved aggregates, but never facility records or patient-level records. Parent-authority administrators use this scope for parent operations; facility operations require a non-null facility assignment.
- Tenant consistency is enforced with composite foreign keys such as `(tenant_id, organization_id)`, `(tenant_id, facility_id)`, `(tenant_id, membership_id)`, `(tenant_id, patient_id)`, and `(tenant_id, record_id)`, backed by same-tenant unique keys. Tenant-scoped natural references use unique constraints such as `(tenant_id, synthetic_reference)`.
- Resource IDs, token claims, and client-selected context identifiers never establish authorization. Cross-tenant sharing is denied in this prototype; no sharing or referral permission exists.
- Audit event IDs are immutable UUIDs. `actor_user_id` may be nullable for rejected unauthenticated requests; membership, assignment, and active-context references may be nullable when unavailable. Events are append-only, retained for the documented prototype evaluation period, and contain no passwords, tokens, or unnecessary patient content.
- The active context consists of a server-issued `active_context_id`, user account, membership, assignment, role set, issued-at, expiry, and revocation state. It is revalidated on every protected request. Activation, switching, refresh, logout, revocation, expiry, and replay rules are defined in the API specification.

## 16. Canonical read-only AI tools

The initial mock adapter exposes exactly five read-only tools: `get_my_records`, `get_authorized_record`, `explain_stored_triage`, `list_authorized_facilities`, and `get_authorized_aggregate`. Each receives only typed resource/filter arguments, never tenant authority, role claims, or a confirmation field. The backend resolves the authenticated user’s active context, checks the tool permission and target scope, invokes the application service, limits output fields, and records an audit event. Unsupported write requests receive a denial and are never converted into a confirmation workflow.

## 17. Canonical triage contract

The request contains `patient_id`, `age_years`, `temperature_c`, `heart_rate_bpm`, `respiratory_rate_bpm`, `consciousness`, and `symptom_severity`. The server selects `rule_version`; clients cannot choose an arbitrary version. The response contains `assessment_id`, `patient_id`, optional `record_id`, `category`, `rule_version`, `model_type=simulated-rule-based`, and a disclaimer. Persistence stores the validated input snapshot, tenant, patient, optional same-patient record, category, rule version, and timestamp. A triage assessment must reference a patient; a healthcare record is optional. Rule versions are immutable and approved server-side. Thresholds are synthetic demonstration rules, not clinical standards.

The proposed synthetic rules are: High for unresponsive consciousness, temperature >= 40.0, heart rate >= 150, respiratory rate >= 35, or severity >= 9; Medium for confused consciousness, temperature >= 38.5, heart rate 120–149, respiratory rate 25–34, or severity 5–8; Low otherwise. High has precedence. These thresholds require owner approval and are not clinical criteria.

The nine supporting artifacts listed in Section 14 were checked against this main design: the ERD, role matrix, permission catalogue, security matrix, API/triage specification, roadmap, traceability matrix, change log, and consistency report. They use the same scopes, permissions, lifecycle, constraints, five tools, triage contract, and planned-only status.

## Approval gate

No application code should be written until the owner approves the architecture and decisions above. After approval, implementation and test evidence should be recorded against the requirements and milestones in this document.
