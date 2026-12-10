# Implementation Roadmap and Acceptance Criteria

Status: planned milestones; no milestone is complete. No implementation or test execution is claimed.

## Design-review gate

Before M1, the owner must approve the Flask stack, ERD, role matrix, authentication lifecycle, triage rules, AI mock boundary, HMS module classification, and traceability matrix. M1 cannot begin until this gate is recorded as approved.

## HMS module classification

| Module | Classification | Planned boundary |
|---|---|---|
| Tenant/organization/facility management, identity/memberships/assignments/RBAC, synthetic patients/records, REST API, triage, AI tools, audit | Core research implementation | Required to evaluate the thesis objectives |
| Authorized aggregate reporting | Simplified demonstration | Only synthetic, minimal context workflows needed to test hierarchical scope |
| Pharmacy, laboratory, radiology, blood bank, procurement/inventory, HR/payroll, full accounting/payments, production telemedicine, live integrations | Deferred or excluded | Not required for the research prototype |

| Milestone | Deliverables | Acceptance criteria |
|---|---|---|
| M0 decisions | Architecture record, role matrix, API contract, triage rules, traceability | Owner approves open decisions; objectives map to components/tests |
| M1 foundation | Flask skeleton, PostgreSQL schema design/migrations later, entities, authentication context | Tenant-consistent relationships; active memberships resolved; no secrets in source; only after design-review approval |
| M2 policy/resources | Policy service, repositories, synthetic records, protected routes | Same-tenant cases pass; cross-tenant/wrong-facility cases fail |
| M3 API contract | Versioned endpoints, schemas, errors, OpenAPI, Postman collection | Status codes and validation match contract; IDs cannot bypass scope |
| M4 triage | Rules, persistence, retrieval, unit/integration tests | Low/Medium/High, invalid, boundary, precedence, repeatability, scope cases pass |
| M5 AI tools | Small retrieval/explanation allow-list, active-context propagation, re-authorization, audit | Direct and AI decisions are equivalent; injection/malformed calls fail safely; AI cannot classify or alter triage |
| M6 React demo | Minimal login, scoped records, triage, selected AI views | UI demonstrates research paths and remains separate from authorization |
| M7 evaluation | Pytest, Postman results, security matrix, performance conditions, limitations | Evidence distinguishes implemented, partial, tested, and deferred work |

These are design gates, not completed results. Synthetic-only data and documentation traceability continue throughout.
