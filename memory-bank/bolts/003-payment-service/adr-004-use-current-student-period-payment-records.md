---
bolt: 003-payment-service
created: 2026-04-26T18:15:13Z
status: accepted
superseded_by: null
---

# ADR-004: Use Current Student-Period Payment Records for MVP

## Context

The payment service needs to show the latest paid, pending, or overdue status for each student by month or term. The MVP stories require status tracking and dashboard summaries, but they do not require a payment status change ledger, receipts, invoices, audit trails, or automated billing.

## Decision

Store one current `student_payments` record per `student_id` and `payment_period_id`. The create endpoint will act as an upsert: it creates the record if it does not exist and updates the latest status/payment fields if it does.

## Rationale

This keeps the MVP focused on the admin's immediate question: what is the current payment status for each student and period? A current-record model makes summaries simple, avoids premature audit-log complexity, and satisfies the story requirement that updates show the latest paid, pending, or overdue status.

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Append-only payment status ledger | Preserves full status history and audit trail | Adds reporting, reconciliation, and UI complexity | MVP does not require payment history or audit workflows |
| Separate payment attempts and statuses | Better fit for online checkout integrations | Requires provider concepts that are explicitly out of scope | Online payment providers are deferred |
| Allow duplicate student-period records | Simple writes | Makes dashboard summaries ambiguous and requires duplicate resolution | Admin needs one current status per student and period |

## Consequences

### Positive

- Dashboard summaries can count current statuses directly.
- Admin updates are simple and deterministic.
- The data model stays small while payment provider integrations are out of scope.

### Negative

- Historical status changes are not preserved.
- Mistaken updates overwrite the previous status.
- Future audit or receipt workflows may require a new ledger table.

### Risks

- **Risk**: The school later needs payment history for audits or reconciliation.
  - **Mitigation**: Add a separate payment events or status history table later without changing the current summary contract.

## Related

- **Stories**: 002-track-student-payments, 003-payment-status-summary
- **Standards**: data-stack PostgreSQL and coding-standards API-first structured errors
- **Previous ADRs**: ADR-001, ADR-002, ADR-003
