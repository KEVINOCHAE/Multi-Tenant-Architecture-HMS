# AGENTS.md
# Project Instructions: Secure Multi-Tenant AI-Assisted Healthcare Management System

## 1. Project Identity

This project is an academic research prototype developed as part of a Master of Software Engineering thesis at Nankai University.

**Research title:**

Design and Evaluation of a Secure Multi-Tenant Architecture for AI-Agent-Assisted Healthcare Management Systems.

The system must demonstrate the research objectives described in the approved thesis document located at:

C:\Users\Hp\Desktop\SOFTWARE SYSTEMS\NKU PROJECTS & THESIS\Multi-Tenant Architecture-HMS\docs\FINAL THESIS PROPOSAL OCHAYE KEVIN ODHIAMBO.pdf

or its zipped Latex source code located at:

C:\Users\Hp\Desktop\SOFTWARE SYSTEMS\NKU PROJECTS & THESIS\Multi-Tenant Architecture-HMS\docs\FINAL THESIS PROPOSAL OCHAYE KEVIN ODHIAMBO.zip

The thesis is the primary source of truth for the research scope, objectives, terminology, proposed architecture, methodology and expected evaluation.

Before implementing anything, inspect the thesis and extract its relevant requirements.

Do not silently change the approved research direction.

## 2. Primary Research Objectives

The implementation must focus on demonstrating:

1. Secure multi-tenancy architecture.
2. Strong isolation of tenant data and operations.
3. Hierarchical organizational and facility-level access control.
4. Role-Based Access Control (RBAC).
5. Secure integration of an AI assistant and controlled AI-agent tools.
6. General application, API and data security.
7. Systematic security and functional evaluation.

The system is a research prototype, not a complete commercial hospital management platform.

## 3. Scope Control

Prioritize features that directly support the research objectives.

Avoid unnecessary modules such as:
- Pharmacy management.
- Laboratory management.
- Radiology management.
- Blood bank management.
- Procurement and inventory.
- Human resources and payroll.
- Full accounting and payment processing.
- Unnecessary third-party integrations.

Do not implement additional modules unless they are justified by the thesis objectives or explicitly approved by the project owner.

## 4. Multi-Tenant Architecture

The system must support different healthcare organizational arrangements.

### Public-sector organizational structure

A parent public healthcare authority may manage multiple subordinate healthcare facilities.

The architecture must support:
- Parent authority-level access.
- Facility-level access.
- Authorized hierarchical oversight.
- Restrictions preventing one facility from accessing another facility's records without permission.

### Private healthcare organizations

Independent private healthcare organizations must operate as separate tenants.

One private tenant must not access another tenant's data.

### Core isolation principle

Tenant identity and authorization context must be established and validated on the server side.

Never trust a tenant ID, facility ID, organization ID or role supplied by the frontend as proof of authorization.

Every protected operation must independently enforce the appropriate access restrictions.

Use defense-in-depth where appropriate. Database-level protections such as PostgreSQL Row-Level Security may be considered, but must be properly configured and tested if implemented.

## 5. Authorization Model

Implement authorization using a combination of:

- Authenticated user identity.
- Tenant membership.
- Organizational and facility scope.
- Assigned role.
- Required permission.
- Requested action.
- Target resource.
- Explicit sharing or approval rules where applicable.

RBAC alone is insufficient.

A user must only access resources permitted by their organizational scope and assigned permissions.

Enforce authorization on the backend, not merely through frontend navigation or hidden interface elements.

## 6. AI Assistant and Agent Security

The AI assistant must operate through controlled, explicitly permitted tools.

The AI assistant must NOT:

- Directly access the database.
- Bypass backend authorization.
- Decide its own permissions.
- Trust user-supplied tenant or facility identifiers.
- Execute unrestricted database queries.
- Perform consequential operations without required authorization and confirmation.

Every AI tool invocation must be independently validated by the backend.

Validation must include:
- Authenticated user.
- Tenant context.
- Facility or organizational scope.
- Role and permissions.
- Target resource.
- Action being requested.
- Validated tool arguments.

Require human confirmation for consequential operations where appropriate.

The AI assistant may retrieve and explain information that the authenticated user is authorized to access.

## 7. Simulated Triage

The prototype may include a deterministic, rule-based triage assessment.

Requirements:
- Use synthetic patient information.
- Produce Low, Medium or High risk classifications.
- Ensure identical inputs produce consistent outputs.
- Document the rules and validation tests.
- Keep the triage assessment separate from the AI assistant.

The system must clearly state that the triage functionality is a research simulation, not a clinical diagnosis or clinically validated medical decision-support system.

The AI assistant must not independently determine or alter the deterministic triage classification.

## 8. Proposed Technology Stack

Use the following as the initial proposed stack, subject to verification against the approved thesis and project owner's confirmation:

- Backend: Python and FastAPI.
- Database: PostgreSQL.
- Frontend: React.
- API architecture: REST.
- Authentication: Secure token-based authentication.
- Authorization: RBAC combined with tenant and organizational scope.
- Testing: Pytest and appropriate frontend testing tools.
- Version control: Git.

Prefer simple, maintainable and well-documented implementations.

Avoid unnecessary microservices and architectural complexity.

## 9. Security Requirements

Consider and implement appropriate protections for:

- Authentication.
- Authorization.
- Tenant isolation.
- Input validation.
- API security.
- Password storage.
- Token management.
- Secure configuration and secret management.
- Audit logging.
- Rate limiting.
- Error handling.
- Secure database access.
- Protection against common web application vulnerabilities.

Never commit passwords, API keys, tokens, database credentials or other secrets to Git.

Use environment variables and an example environment configuration file.

## 10. Testing and Evaluation

Testing must provide evidence for the thesis evaluation.

Prioritize:

1. Functional correctness.
2. Cross-tenant isolation.
3. Unauthorized access prevention.
4. Hierarchical facility-level access restrictions.
5. RBAC enforcement.
6. AI tool authorization.
7. Triage consistency.
8. Audit logging and traceability.
9. API reliability and performance.

Include both authorized and unauthorized test cases.

Record actual test results and execution conditions.

Never invent performance measurements, test results, security findings or implementation evidence.

## 11. Academic Research Integrity

The implementation must accurately reflect what has actually been developed.

Do not claim that a feature is implemented unless it exists and has been tested.

Do not fabricate screenshots, test results, performance statistics or evaluation findings.

Keep useful records of:
- Architecture decisions.
- Database schemas.
- API endpoints.
- Security controls.
- Test cases.
- Test outputs.
- Known limitations.
- Implementation changes.

These records will support the thesis implementation and evaluation chapters.

## 12. Development Workflow

Work incrementally.

Before implementing a major feature:

1. Explain its purpose.
2. Identify the relevant research objective.
3. Propose the design.
4. Identify security implications.
5. Implement the feature.
6. Write and execute tests.
7. Report the results.

Do not rewrite unrelated working code without justification.

Do not introduce unnecessary dependencies.

Do not proceed with major architectural changes without explaining their implications and obtaining approval.

Maintain readable, modular, documented code.

## 13. Initial Development Instruction

The first task is NOT to build the entire application.

First inspect the approved thesis document and this project instruction file.

Then prepare:

1. A summary of the thesis objectives relevant to system implementation.
2. A list of functional and non-functional requirements.
3. A proposed system architecture.
4. A proposed tenant and organizational data model.
5. A proposed authorization model.
6. A proposed database schema.
7. A phased implementation roadmap.
8. A list of assumptions, ambiguities and decisions requiring approval.

Compare the proposed design against the thesis.

Do not start full implementation until the project owner reviews and approves the architecture and development plan.