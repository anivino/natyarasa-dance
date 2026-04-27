---
bolt: 003-payment-service
created: 2026-04-26T18:15:13Z
status: accepted
superseded_by: null
---

# ADR-005: Use Direct Student References for Payments

## Context

Payment records require a valid student and must remain readable when students are later archived. The school operations service owns student records in the same FastAPI/PostgreSQL backend, and online payment providers or external integrations are out of MVP scope.

## Decision

Reference school operations students directly from payment records using `student_payments.student_id -> students.id`. The payment service will validate student existence and active status for new records, while preserving historical payment records if the student is later archived.

## Rationale

Direct relational references are the simplest reliable integration for the current monolithic backend and shared PostgreSQL data model. They preserve referential integrity, support dashboard summaries, and align with ADR-003's requirement that archived school records remain available for historical payment records.

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Duplicate student snapshots in payment records | Historical display does not need joins | Creates stale duplicated data and weakens validation | School operations already owns student records |
| Integrate through internal REST calls | Stronger service boundary | Adds network-style failure modes inside one backend | Current backend is a single FastAPI application |
| Event-driven payment read model | Decouples payment summaries from student tables | Adds event infrastructure and sync concerns | MVP scale and architecture do not justify it |

## Consequences

### Positive

- Student existence is enforced through relational integrity.
- Payment records remain tied to the same stable student IDs used by admin screens.
- Future reports can join payments and student data without extra synchronization.

### Negative

- Payment persistence is coupled to the school operations schema.
- Cross-domain migrations must preserve the student table contract.
- Archived student display needs status-aware UI/API behavior.

### Risks

- **Risk**: Future service extraction would require replacing direct foreign keys with an integration boundary.
  - **Mitigation**: Keep student validation behind repository/service methods so the implementation can move later.

## Related

- **Stories**: 002-track-student-payments, 003-payment-status-summary
- **Standards**: data-stack PostgreSQL and backend domain/service/repository organization
- **Previous ADRs**: ADR-003
