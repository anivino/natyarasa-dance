---
bolt: 002-school-operations-service
created: 2026-04-26T17:55:47Z
status: accepted
superseded_by: null
---

# ADR-003: Archive Operational Records Instead of Deleting Them

## Context

The school operations service manages students, classes, programs, dance options, assignments, and registration records. These records will be referenced by admin screens, dashboard counts, future payment records, and historical school context. The MVP requires admins to remove inactive records from active workflows while preserving assignment and registration history.

## Decision

Use archive semantics for operational records instead of destructive deletion. Programs, dance options, classes, and students will keep a `status` and `archived_at` timestamp. Default list and count APIs will exclude archived records, while historical links and explicit historical views can still access archived records.

## Rationale

Archiving matches the school workflow better than deletion because a class, student, or program can become inactive without losing payment, registration, or assignment context. It also keeps future payment and reporting features from depending on records that might otherwise disappear.

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Hard delete records | Simple API behavior and smaller tables | Breaks historical references and future payment/reporting links | School operations data has history value and will be referenced by later units |
| Soft delete with only `deleted_at` | Common implementation pattern | The term "deleted" implies removal rather than normal business archive behavior | The admin workflow is archive/inactive, not deletion |
| Separate archive tables | Keeps active tables small | Adds migration and query complexity before MVP scale requires it | School-scale data does not justify the added operational complexity |

## Consequences

### Positive

- Historical assignments, registrations, and future payments can retain stable references.
- Admin lists and dashboard counts can stay focused on active records by default.
- Archive operations are safer and can be idempotent.

### Negative

- Queries must consistently filter active records by default.
- Unique constraints need deliberate handling when archived records remain in the same table.
- Admin UI may need explicit affordances for viewing archived records later.

### Risks

- **Risk**: Future queries accidentally include archived records in active workflows.
  - **Mitigation**: Put active-only defaults in repository list/count methods and cover them with tests.
- **Risk**: Archived referenced records may confuse admins when shown in historical assignments.
  - **Mitigation**: Response schemas and UI displays should expose record status clearly.

## Related

- **Stories**: 001-manage-classes, 002-manage-students, 003-manage-programs, 004-manage-dance-options, 005-admin-created-registration-records
- **Standards**: data-stack PostgreSQL and coding-standards API-first structured errors
- **Previous ADRs**: ADR-001, ADR-002
