---
last_updated: 2026-04-26T18:15:13Z
total_decisions: 5
---

# Decision Index

This index tracks all Architecture Decision Records (ADRs) created during Construction bolts.
Use this to find relevant prior decisions when working on related features.

## How to Use

**For Agents**: Scan the "Read when" fields below to identify decisions relevant to your current task. Before implementing new features, check if existing ADRs constrain or guide your approach. Load the full ADR for matching entries.

**For Humans**: Browse decisions chronologically or search for keywords. Each entry links to the full ADR with complete context, alternatives considered, and consequences.

---

## Decisions

### ADR-005: Use Direct Student References for Payments
- **Status**: accepted
- **Date**: 2026-04-26
- **Bolt**: 003-payment-service (003-payment-service)
- **Path**: `bolts/003-payment-service/adr-005-use-direct-student-references-for-payments.md`
- **Summary**: Payment records require a valid student and must remain readable when students are later archived. Reference school operations students directly from payment records using `student_payments.student_id -> students.id`.
- **Read when**: Working on payment records, student references, school operations schema changes, archived student behavior, payment reporting, or future service extraction.

### ADR-004: Use Current Student-Period Payment Records for MVP
- **Status**: accepted
- **Date**: 2026-04-26
- **Bolt**: 003-payment-service (003-payment-service)
- **Path**: `bolts/003-payment-service/adr-004-use-current-student-period-payment-records.md`
- **Summary**: The payment service needs to show the latest paid, pending, or overdue status for each student by month or term. Store one current `student_payments` record per `student_id` and `payment_period_id`.
- **Read when**: Working on payment status updates, dashboard payment summaries, payment history, audit trails, receipts, or future online payment integrations.

### ADR-003: Archive Operational Records Instead of Deleting Them
- **Status**: accepted
- **Date**: 2026-04-26
- **Bolt**: 002-school-operations-service (002-school-operations-service)
- **Path**: `bolts/002-school-operations-service/adr-003-archive-operational-records.md`
- **Summary**: The school operations service manages students, classes, programs, dance options, assignments, and registration records. Use archive semantics for operational records instead of destructive deletion.
- **Read when**: Working on school operations records, admin management screens, active counts, student/class/program references, registration history, payment records, reporting, or archive/delete behavior.

### ADR-002: Use PostgreSQL-Backed Server-Side Sessions
- **Status**: accepted
- **Date**: 2026-04-26
- **Bolt**: 001-auth-service (001-auth-service)
- **Path**: `bolts/001-auth-service/adr-002-postgresql-backed-server-side-sessions.md`
- **Summary**: The auth design needs protected admin pages and APIs, logout, session expiry, and a simple integration path between Next.js and FastAPI. Use server-side admin sessions stored in PostgreSQL and expose the raw session token only through a secure HTTP-only cookie.
- **Read when**: Working on session validation, protected API dependencies, logout, cookies, admin UI authentication, or future auth/session storage changes.

### ADR-001: Use Self-Managed Admin Authentication for MVP
- **Status**: accepted
- **Date**: 2026-04-26
- **Bolt**: 001-auth-service (001-auth-service)
- **Path**: `bolts/001-auth-service/adr-001-self-managed-admin-auth.md`
- **Summary**: The project standards initially left authentication as TBD, but the approved MVP requires the Natyarasa Director/admin to sign in before accessing dashboard and management features. Implement self-managed admin email/password authentication in the FastAPI backend for MVP.
- **Read when**: Working on authentication flows, admin account bootstrap, password hashing, auth provider choices, protected routes, or future managed-auth migration.
