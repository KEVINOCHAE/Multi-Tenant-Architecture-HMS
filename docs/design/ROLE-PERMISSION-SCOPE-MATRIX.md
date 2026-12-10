# Role, Permission, and Scope Matrix

Status: proposed policy baseline; exact names and exceptions require approval.

The account is the identity; a membership connects it to one tenant; an organizational assignment limits that membership to an organization or facility; a role grants candidate permissions; and the active security context is the server-validated combination used for each request. A user may have multiple memberships and assignments, but selecting one never grants permissions outside that validated context.

| Role | Tenant scope | Organizational/resource boundary | Exact permissions and limits |
|---|---|---|---|
| Platform administrator | Platform; no implied clinical tenant access | Platform configuration only | `tenant.read`, audited platform support; deny patient records, triage, and cross-tenant clinical access by default |
| Parent-authority administrator | One public authority tenant | Parent organization and explicitly assigned subordinate facilities | `organization.manage`, `facility.read`, `facility.manage`, `aggregate.read`, `audit.read`; patient-level records denied by baseline policy unless separately approved |
| Facility administrator | One tenant | One assigned facility only | `facility.read`, `facility.manage`, `record.create`, `record.read`, `record.update`, `triage.execute`, `triage.read`, `user.manage` for users in that facility, and `role.assign` only from an approved bounded role set; cannot access sibling facilities |
| Clinician | One tenant | Assigned facility and assigned patient/care scope | `record.read`, conditional `record.create`/`record.update`, `triage.execute`, `triage.read`, `ai.tool.use`; no role or membership administration |
| Nurse | One tenant | Assigned facility and assigned patient/care scope | `record.read`, conditional limited `record.update`, `triage.execute`, `triage.read`, `ai.tool.use`; no unrestricted clinician or facility administration |
| Patient | One tenant | Own identity and explicitly permitted own resources | Own `record.read`, permitted own submissions, own `triage.execute`/`triage.read` if enabled; no other patient, facility, aggregate, or administration access |
| Private organization user | One private tenant | Assigned organization/facility | No generic unrestricted role: receives one or more approved roles and is limited to the corresponding assignment and resource scope |

The authoritative permission identifiers are defined in [PERMISSION-CATALOGUE.md](PERMISSION-CATALOGUE.md). `user.manage` permits creating, disabling, and updating basic membership data only within the administrator’s facility; `assignment.manage` separately controls organizational/facility assignment changes. Neither permits self-modification, cross-facility changes, or granting roles above the caller’s role ceiling. `role.assign` is separately checked and permits only approved roles within the target assignment. These names are technical recommendations, not thesis-mandated names.

Organizational scope identifies a parent organization or authority hierarchy; facility scope identifies one service location; patient/care scope identifies explicitly assigned patients or care resources within that facility. Parent administrators receive aggregate scope by default, not patient/care scope.

Every decision also checks identity, active membership, active organization/facility assignment, target tenant, resource relationship, and action arguments. Cross-tenant sharing is denied, and no role overrides tenant isolation.
