---
unit: 003-payment-service
intent: 001-natyarasa-school-platform
phase: inception
status: ready
created: 2026-04-26T15:13:20Z
updated: 2026-04-26T15:13:20Z
unit_type: backend
default_bolt_type: ddd-construction-bolt
---

# Unit Brief: Payment Service

## Purpose

Track payment options and student payment statuses by month or term for admin review.

## Scope

### In Scope
- Payment option management.
- Student payment status tracking.
- Monthly or term-based payment periods.
- Paid, pending, and overdue status summaries.

### Out of Scope
- Real online checkout.
- Payment provider webhooks.
- Invoices and receipts.

---

## Assigned Requirements

| FR | Requirement | Priority |
|----|-------------|----------|
| FR-5 | Payment Options and Tracking | Must |

---

## Domain Concepts

### Key Entities
| Entity | Description | Attributes |
|--------|-------------|------------|
| PaymentOption | Available payment method or plan | id, name, description, active status |
| PaymentPeriod | Month or term being tracked | id, label, start date, end date |
| StudentPayment | Student payment status for a period | student id, period id, amount, status, notes |

### Key Operations
| Operation | Description | Inputs | Outputs |
|-----------|-------------|--------|---------|
| Manage Payment Option | Create, edit, archive payment options | option data | payment option |
| Record Payment Status | Set status for student and period | student, period, status | payment record |
| Summarize Payments | Count paid, pending, overdue statuses | filters | summary |

---

## Story Summary

| Metric | Count |
|--------|-------|
| Total Stories | 3 |
| Must Have | 3 |
| Should Have | 0 |
| Could Have | 0 |

### Stories

| Story ID | Title | Priority | Status |
|----------|-------|----------|--------|
| 001-manage-payment-options | Manage payment options | Must | ready |
| 002-track-student-payments | Track student payments | Must | ready |
| 003-payment-status-summary | Payment status summary | Must | ready |

---

## Dependencies

### Depends On
| Unit | Reason |
|------|--------|
| 001-auth-service | APIs require protected admin access |
| 002-school-operations-service | Payment records require student references |

### Depended By
| Unit | Reason |
|------|--------|
| 004-admin-ui | UI displays payment tracking and summaries |

### External Dependencies
| System | Purpose | Risk |
|--------|---------|------|
| None for MVP | Online payment providers are deferred | Low |

---

## Technical Context

### Suggested Technology

FastAPI service/repository layer with SQLAlchemy models for payment options, payment periods, and student payment records.

### Integration Points
| Integration | Type | Protocol |
|-------------|------|----------|
| School Operations Service | Data/API | Student references |
| Admin UI | API | REST |
| PostgreSQL | DB | SQL |

### Data Storage
| Data | Type | Volume | Retention |
|------|------|--------|-----------|
| Payment options/periods/statuses | SQL | School-scale | Financial retention policy TBD |

---

## Constraints

- Payment status must always reference a valid student and period.
- Payment provider checkout is out of MVP scope.

---

## Success Criteria

### Functional
- [ ] Admin can manage payment options.
- [ ] Admin can track paid, pending, and overdue statuses per student and period.
- [ ] Dashboard summaries can be computed from payment records.

### Non-Functional
- [ ] Invalid payment records cannot be saved.

### Quality
- [ ] All acceptance criteria met.
- [ ] Tests cover period/status validation.

---

## Bolt Suggestions

| Bolt | Type | Stories | Objective |
|------|------|---------|-----------|
| 003-payment-service | DDD | 001-003 | Implement payment tracking |
