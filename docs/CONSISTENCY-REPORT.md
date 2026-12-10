# Design Consistency Report

The nine supporting artifacts listed in Section 14 of the main design were checked against one canonical vocabulary and model:

- Flask, PostgreSQL, minimal React, REST/JSON, Pytest, and Postman.
- User account -> tenant membership -> organizational assignment -> membership role -> active server context.
- Null facility assignment means organization-level scope only.
- Patient-care assignment is the only patient-level clinician/nurse boundary.
- Every triage assessment references a patient and optionally a same-patient healthcare record.
- The five AI tools are read-only and pass through backend policy enforcement.
- Appointments and consultations are excluded from the prototype.
- Authorized aggregate reporting is the only simplified demonstration module retained beyond the core research components.
- Cross-tenant sharing is denied and PostgreSQL RLS is excluded from the initial scope; sharing grants are absent from the active ERD and permission catalogue.
- All artifacts distinguish planned, implemented, integrated, and tested; no milestone is complete.
- The API request contains no AI confirmation field, and all five tool names and permissions match the main design.
- Parent organization-level assignments permit subordinate-facility metadata management only; they do not permit patient, record, or triage access.
- Patients are facility-specific; patient-care assignments must match the patient facility.
- `PERMISSION-CATALOGUE.md` is the authority for permission identifiers; the API, role matrix, main design, and AI tool catalog refer to the same identifiers.
- Triage requires `patient_id`, permits nullable `record_id`, and uses server-selected immutable rule versions in all artifacts.
- The exhaustive traceability matrix covers FR1–FR11, NFR1–NFR11, and references T01–T27.

## Document checklist

| Document | Checked against canonical model | Result |
|---|---|---|
| `TECHNICAL-DESIGN.md` | Stack, scope, entities, lifecycle, AI, triage, permissions | Aligned |
| `design/ERD.md` | Keys, tenant constraints, assignment cardinality, audit fields | Aligned |
| `design/API-AND-TRIAGE-SPEC.md` | Endpoint permissions, context header/lifecycle, five tools, triage schemas | Aligned |
| `design/ROLE-PERMISSION-SCOPE-MATRIX.md` | Roles, ceilings, patient/care and facility scope | Aligned with catalogue |
| `design/PERMISSION-CATALOGUE.md` | Identifier authority and restrictions | Canonical |
| `design/SECURITY-THREAT-TEST-MATRIX.md` | T01–T27 and cross-cutting positive/equivalence checks | Aligned |
| `design/IMPLEMENTATION-ROADMAP.md` | Flask stack, scope, planned status, design gate | Aligned |
| `TRACEABILITY-MATRIX.md` | FR/NFR references and T01–T27 support | Aligned |
| `CHANGELOG-DESIGN-REVISION.md` | Completed documentation corrections versus decisions | Updated |

No implementation or test result is represented as completed. The word “aligned” means documentation agreement, not verified runtime behavior.

## Remaining unresolved decisions

1. Owner approval of Argon2id work factor, access-token lifetime, the seven-day inactivity and 30-day absolute refresh-token lifetimes, and retention period for audit events.
2. Owner approval of whether the proposed `patient_care_assignments` relationship is retained for the prototype or replaced by a simpler facility-wide care scope.
3. Owner approval of exact synthetic triage thresholds; they are not clinical criteria.
4. Owner approval of the final role ceiling map, especially which roles may administer facility users and assign roles.

No other known cross-document contradiction remains after the current documentation cross-check. The remaining items above are owner decisions, not contradictions; these statements are design decisions, not implementation or test evidence.
