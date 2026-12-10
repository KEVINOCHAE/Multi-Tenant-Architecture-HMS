# Requirements and Test Traceability Matrix

Status: planned evidence map; no implementation or tests are claimed.

| ID | Architecture component/API | Planned test evidence |
|---|---|---|
| FR1 | Tenant, organization, facility management; `/tenants`, `/organizations`, `/facilities` | T01–T07, T19–T20 |
| FR2 | Active context, policy service, tenant-aware repositories; all protected resources | T01–T04, T16–T20, T21–T26 |
| FR3 | Flask REST layer; all `/api/v1` routes | T01–T04, T21–T26; Postman contract evidence |
| FR4 | Synthetic patient/record service; `/patients`, `/records` | T01–T07, T21–T25 |
| FR5 | Triage validation service; `POST /triage` | Triage invalid, boundary, and malformed-input cases |
| FR6 | Deterministic triage rules; `POST /triage` response | Triage Low/Medium/High and precedence cases |
| FR7 | Authentication, validation, error handlers | T04, T06, T08–T11, T16–T20 |
| FR8 | Triage persistence; `GET /triage/{id}` | T01–T04, triage persistence/retrieval scope cases |
| FR9 | RBAC, organizational assignments, patient-care assignments | T02–T07, T16–T20, T26 |
| FR10 | Read-only AI mock adapter; `POST /ai/tool-calls` | T08–T13, T27 |
| FR11 | Audit service; `/audit-events` | T10–T15, audit-field review |
| NFR1 | Authentication and centralized policy enforcement | T04–T20 |
| NFR2 | Tenant-aware repositories and composite constraints | T01–T04, T21–T26 |
| NFR3 | API operational test harness | Documented representative response-time observations |
| NFR4 | Flask error handling and transaction boundaries | T04, T06, T11, T16–T20 |
| NFR5 | Modular monolith boundaries | Code-review and component-status evidence after implementation |
| NFR6 | Multiple tenant/organization fixture model | T01–T04, T21–T26 |
| NFR7 | Minimal React demonstration, if retained | Documented UI assessment only if performed |
| NFR8 | PostgreSQL keys, constraints, and relationships | Schema review and integrity test evidence |
| NFR9 | Versioned HTTP/JSON API | Postman contract evidence |
| NFR10 | Read-only AI allow-list and backend authorization | T08–T13, T27 |
| NFR11 | Append-only audit events with minimal data | T14–T15 and audit-field review |

T01–T27 are defined in `design/SECURITY-THREAT-TEST-MATRIX.md`; each negative case requires a positive authorized counterpart. Milestones remain planned until evidence is produced.
