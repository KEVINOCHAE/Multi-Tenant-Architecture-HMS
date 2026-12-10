# Authoritative Permission Catalogue

Status: proposed policy catalogue; no permission implementation or test execution is claimed.

| Identifier | Description | Resource | Scope | Applicable roles | Restrictions |
|---|---|---|---|---|---|
| `tenant.read` | Read permitted tenant metadata | Tenant | Membership tenant | Platform, parent authority, private assigned users | No other tenant data |
| `organization.read` | Read organization metadata | Organization | Active organization assignment | Parent authority, facility administrator, private assigned users | Parent hierarchy only |
| `organization.manage` | Create/update organization metadata | Organization | Assigned parent organization | Parent authority; platform setup only | No clinical records or role escalation |
| `facility.read` | Read facility metadata | Facility | Assigned facility or parent organization | Parent authority, facility administrator, clinical roles | No sibling facility records |
| `facility.manage` | Create/update facility metadata only | Facility | Assigned parent organization | Parent authority | Cannot change tenant/parent, memberships, assignments, care scope, or clinical data; does not grant patient access |
| `patient.read` | Read permitted patient identity/demographic fields | Patient | Own patient or active care assignment | Patient, clinician, nurse, facility administrator within scope | Field-level policy applies |
| `patient.manage` | Create/update synthetic patient administrative fields | Patient | Assigned facility | Facility administrator; approved records users | Cannot change tenant or grant care scope |
| `record.create` | Create synthetic healthcare record | Healthcare record | Assigned facility/patient-care scope | Facility administrator, clinician, nurse where assigned | Server assigns tenant/facility |
| `record.read` | Read permitted record fields | Healthcare record | Own patient or active patient-care assignment | Patient, clinician, nurse, facility administrator | Field-level policy applies |
| `record.update` | Update permitted record fields | Healthcare record | Active patient-care/facility scope | Facility administrator, clinician, nurse by field policy | No tenant/facility reassignment |
| `triage.execute` | Submit deterministic triage input | Triage assessment | Patient scope and assigned facility | Patient, clinician, nurse, facility administrator | Server selects rule version |
| `triage.read` | Read stored assessment | Triage assessment | Same patient/care/facility scope | Patient, clinician, nurse, facility administrator | Explanation only; no alteration |
| `aggregate.read` | Read approved aggregate metrics | Aggregate | Parent organization or assigned facility | Parent authority, facility administrator, approved private roles | No patient-level disclosure |
| `user.manage` | Create/disable/update bounded user membership data | User/membership | Administrator’s tenant and facility | Facility administrator; parent authority for assigned facilities | Cannot self-modify or cross scope |
| `assignment.manage` | Create/revoke/expire organizational assignments | Assignment | Administrator’s tenant and organization/facility | Parent authority, facility administrator within facility | Cannot grant beyond own scope |
| `role.assign` | Assign an existing role | Membership role | Target organizational assignment | Parent authority, facility administrator | Role-ceiling and no-self-escalation checks |
| `ai.tool.use` | Invoke an allow-listed AI tool | AI tool | Same as underlying operation | Patient, clinician, nurse, administrators as applicable | Supplements, never replaces, underlying permission |
| `audit.read` | Read permitted audit events | Audit event | Administrative tenant/facility scope | Platform, parent authority, facility administrator | No secrets or unnecessary clinical content |

No identifier grants cross-tenant sharing; no sharing/referral permission exists in the initial prototype. A role assignment is valid only when the target assignment is active, belongs to the same membership/tenant, and the caller’s role ceiling allows the target role. `role.assign` never permits self-escalation.
