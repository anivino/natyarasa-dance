---
id: 003-management-screens
unit: 004-admin-ui
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 004-admin-ui
implemented: true
---

# Story: 003-management-screens

## User Story

**As a** Natyarasa Director/admin
**I want** management screens for operational records
**So that** I can maintain students, classes, programs, dance options, and payments

## Acceptance Criteria

- [ ] **Given** I open a management screen, **When** records exist, **Then** I can view them in a scannable list.
- [ ] **Given** I create or edit a record, **When** I save valid data, **Then** the UI reflects the update.
- [ ] **Given** validation fails, **When** I submit, **Then** field-level or user-safe errors are shown.

## Technical Notes

Prefer reusable table/form patterns where they reduce duplication without obscuring feature-specific behavior.

## Dependencies

### Requires
- 001-admin-dashboard-shell
- 001-manage-classes
- 002-manage-students
- 003-manage-programs
- 001-manage-payment-options
- 002-track-student-payments

### Enables
- 004-responsive-futuristic-design

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Empty list | Show clear empty state and create action |
| API failure | Preserve entered form data where practical |

## Out of Scope

- Bulk import/export.
