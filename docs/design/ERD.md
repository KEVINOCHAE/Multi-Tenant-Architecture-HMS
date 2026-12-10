# Proposed Entity-Relationship Diagram

Status: design only; no schema or migration has been implemented.

```mermaid
erDiagram
    TENANT ||--o{ ORGANIZATION : contains
    ORGANIZATION ||--o{ FACILITY : operates
    ORGANIZATION ||--o{ ORGANIZATION : parent_of
    USER_ACCOUNT ||--o{ MEMBERSHIP : holds
    TENANT ||--o{ MEMBERSHIP : grants
    MEMBERSHIP ||--o{ ORGANIZATIONAL_ASSIGNMENT : has
    ORGANIZATION ||--o{ ORGANIZATIONAL_ASSIGNMENT : scopes
    FACILITY ||--o{ ORGANIZATIONAL_ASSIGNMENT : scopes
    ROLE ||--o{ MEMBERSHIP_ROLE : assigned
    ORGANIZATIONAL_ASSIGNMENT ||--o{ MEMBERSHIP_ROLE : constrains
    ROLE ||--o{ ROLE_PERMISSION : grants
    PERMISSION ||--o{ ROLE_PERMISSION : includes
    PATIENT ||--o{ PATIENT_CARE_ASSIGNMENT : assigned
    MEMBERSHIP ||--o{ PATIENT_CARE_ASSIGNMENT : receives
    ORGANIZATIONAL_ASSIGNMENT ||--o{ PATIENT_CARE_ASSIGNMENT : bounds
    TENANT ||--o{ PATIENT : owns
    FACILITY ||--o{ PATIENT : registers
    PATIENT ||--o{ HEALTHCARE_RECORD : has
    TENANT ||--o{ HEALTHCARE_RECORD : owns
    FACILITY ||--o{ HEALTHCARE_RECORD : stores
    HEALTHCARE_RECORD ||--o{ TRIAGE_ASSESSMENT : informs
    PATIENT ||--o{ TRIAGE_ASSESSMENT : subject_of
    TENANT ||--o{ TRIAGE_ASSESSMENT : owns
    USER_ACCOUNT ||--o{ AUDIT_EVENT : causes
    TENANT ||--o{ AUDIT_EVENT : scopes

    ORGANIZATIONAL_ASSIGNMENT {
      uuid id PK
      uuid membership_id FK
      uuid organization_id FK
      uuid facility_id FK
      timestamp active_from
      timestamp active_until
    }

    PATIENT_CARE_ASSIGNMENT {
      uuid id PK
      uuid patient_id FK
      uuid membership_id FK
      uuid organizational_assignment_id FK
      timestamp active_from
      timestamp active_until
    }

    AUDIT_EVENT {
      uuid id PK
      uuid actor_user_id FK
      uuid tenant_id FK
      string membership_id
      string active_context_id
      string action
      string target_type
      string target_id
      string outcome
      string reason_code
      string correlation_id
      timestamp created_at
    }
```

`ORGANIZATIONAL_ASSIGNMENT` is the sole canonical source of validated organization/facility scope. `MEMBERSHIP_ROLE` references an assignment and a role; it does not duplicate scope columns. `PATIENT_CARE_ASSIGNMENT` is the optional patient/care boundary for clinicians and nurses and must be bounded by the same active organizational assignment.

## Entities

`tenants` owns the independent public/private boundary. `organizations` and `facilities` represent hierarchy. `user_accounts` identify people; `memberships` connect them to tenants; `organizational_assignments` grant scope; and `roles`, `membership_roles`, `permissions`, and `role_permissions` represent RBAC. `patients` are synthetic and facility-specific. `healthcare_records` and `triage_assessments` are synthetic tenant-owned resources. `patient_care_assignments` bounds clinician/nurse access. `audit_events` records relevant decisions. Sharing grants are outside the active model and are not represented in this ERD.

The principal key fields are: `tenant(id PK)`, `organization(id PK, tenant_id FK, parent_organization_id FK)`, `facility(id PK, tenant_id FK, organization_id FK)`, `user_account(id PK)`, `membership(id PK, user_id FK, tenant_id FK)`, `organizational_assignment(id PK, membership_id FK, organization_id FK, facility_id nullable FK)`, `role(id PK)`, `permission(id PK)`, `membership_role(id PK, organizational_assignment_id FK, role_id FK)`, `role_permission(role_id FK, permission_id FK)`, `patient(id PK, tenant_id FK, facility_id nullable FK)`, `healthcare_record(id PK, tenant_id FK, patient_id FK, facility_id nullable FK)`, and `triage_assessment(id PK, tenant_id FK, patient_id FK, record_id nullable FK)`. This is the canonical relationship model; no role table duplicates organizational or facility scope.

## Integrity rules

- Every tenant-owned row carries `tenant_id`, directly or through an enforceable relationship.
- `organization.tenant_id`, `facility.tenant_id`, `membership.tenant_id`, `patient.tenant_id`, `healthcare_record.tenant_id`, and `triage_assessment.tenant_id` must resolve to the same tenant for every related relationship.
- Organization parent links must remain within the same tenant; facilities must belong to organizations in the same tenant.
- Memberships, organizational assignments, roles, patient-care assignments, patients, records, and assessments must reject cross-tenant foreign-key combinations.
- A membership role’s organization/facility scope must belong to its membership tenant.
- A triage assessment and linked record must have the same tenant.
- A triage assessment must reference a patient; `record_id` is optional because an assessment may be created before a healthcare record exists. If `record_id` is present, it must reference the same patient and tenant.
- Minimum audit fields are actor, tenant, membership, active context, action, target type/id, outcome, reason code, correlation ID, and timestamp. Audit data must not contain passwords, tokens, or unnecessary patient content.
- Resource IDs are never authorization evidence.
- PostgreSQL Row-Level Security is optional defense in depth and must be tested with the actual non-bypass application role if adopted.

## Required keys and constraints

- `tenants`: primary key `id`; unique `(tenant_type, name)` only where the deployment requires globally unique type/name pairs.
- `organizations`: primary key `id`; unique `(tenant_id, id)`; foreign key `(tenant_id, parent_organization_id)` references an organization in the same tenant.
- `facilities`: primary key `id`; unique `(tenant_id, id)` and `(tenant_id, organization_id, name)`; foreign key `(tenant_id, organization_id)` references the same tenant organization.
- `memberships`: primary key `id`; `user_id` is a foreign key to `user_accounts(id)` and `tenant_id` is a foreign key to `tenants(id)`; unique `(tenant_id, user_id)` for one active membership per user/tenant, with historical revoked memberships distinguished by status/period rather than duplicate active rows.
- `organizational_assignments`: primary key `id`; unique `(membership_id, organization_id, facility_id)` for active assignments; composite foreign keys constrain membership, organization, and optional facility to the same tenant.
- For PostgreSQL nullable `facility_id`, active uniqueness uses two partial unique indexes: one on `(membership_id, organization_id)` where `facility_id IS NULL AND status = 'active'`, and one on `(membership_id, organization_id, facility_id)` where `facility_id IS NOT NULL AND status = 'active'`. Revoked/expired assignments remain historical and do not block a new active assignment.
- `membership_roles`: primary key `id`; unique `(organizational_assignment_id, role_id)`; foreign key to the organizational assignment is the only scope link.
- `patients`: primary key `id`; required `facility_id`; unique `(tenant_id, synthetic_reference)`; composite facility foreign key enforces same tenant.
- `healthcare_records`: primary key `id`; unique `(tenant_id, id)`; composite patient and facility foreign keys enforce same tenant and, where present, the patient’s facility.
- `triage_assessments`: primary key `id`; unique `(tenant_id, id)`; required composite `(tenant_id, patient_id)` foreign key; nullable composite `(tenant_id, record_id)` foreign key; a constraint requires a supplied record to belong to the same patient.
- `patient_care_assignments`: primary key `id`; unique `(membership_id, patient_id, organizational_assignment_id)` for active assignments; all relationships must be same-tenant, the organizational assignment must have a non-null facility, and that facility must equal the patient facility.
- `audit_events`: immutable UUID primary key `id`; nullable UUID references for `actor_user_id`, `membership_id`, `organizational_assignment_id`, and `active_context_id`; indexes on `(tenant_id, created_at)`, `(actor_user_id, created_at)`, and `correlation_id`; no update/delete path in the application model.
