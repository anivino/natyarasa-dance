---
id: 002-track-student-payments
unit: 003-payment-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 003-payment-service
implemented: true
---

# Story: 002-track-student-payments

## User Story

**As a** Natyarasa Director/admin
**I want** to track payment status per student by month or term
**So that** I know who has paid, is pending, or is overdue

## Acceptance Criteria

- [ ] **Given** a student and period exist, **When** I record a payment status, **Then** it is saved against that student and period.
- [ ] **Given** payment status exists, **When** I update paid, pending, or overdue, **Then** the latest status is shown.
- [ ] **Given** invalid student or period data, **When** I save, **Then** validation blocks the record.

## Technical Notes

Support both monthly and term labels in the payment period model.

## Dependencies

### Requires
- 001-manage-payment-options
- 002-manage-students

### Enables
- 003-payment-status-summary

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Duplicate student/period record | Update existing or reject duplicate based on design |
| Archived student | Historical payments remain visible |

## Out of Scope

- Automated billing.
