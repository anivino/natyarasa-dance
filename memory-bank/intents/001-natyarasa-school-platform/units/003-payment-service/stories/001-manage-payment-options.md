---
id: 001-manage-payment-options
unit: 003-payment-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 003-payment-service
implemented: true
---

# Story: 001-manage-payment-options

## User Story

**As a** Natyarasa Director/admin
**I want** to manage payment options
**So that** student payment tracking uses consistent choices

## Acceptance Criteria

- [ ] **Given** I am authenticated, **When** I create a payment option, **Then** it is available for payment tracking.
- [ ] **Given** a payment option exists, **When** I edit or archive it, **Then** changes are saved.
- [ ] **Given** archived payment options exist, **When** active options are listed, **Then** archived options are excluded by default.

## Technical Notes

Payment options represent manual payment methods/plans, not online checkout.

## Dependencies

### Requires
- 002-protected-admin-session

### Enables
- 002-track-student-payments

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Missing option name | Validation error |
| Archived option used historically | Existing records remain readable |

## Out of Scope

- Payment provider integration.
