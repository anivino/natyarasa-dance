---
id: 005-admin-created-registration-records
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
status: complete
priority: should
created: 2026-04-26T15:13:20Z
assigned_bolt: 002-school-operations-service
implemented: true
---

# Story: 005-admin-created-registration-records

## User Story

**As a** Natyarasa Director/admin
**I want** to create student records from registration information
**So that** enquiries or offline registrations become manageable student data

## Acceptance Criteria

- [ ] **Given** I have registration details, **When** I create a student record, **Then** required registration fields are captured.
- [ ] **Given** a student is created, **When** I assign classes/programs, **Then** assignments are saved.
- [ ] **Given** public registration is not available, **When** registration data is needed, **Then** admin-created records satisfy MVP needs.

## Technical Notes

This story is the MVP registration baseline and does not create public forms.

## Dependencies

### Requires
- 002-manage-students

### Enables
- Future public registration

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Partial registration data | Required-field validation blocks save |
| Duplicate contact details | Warn or allow based on design decision |

## Out of Scope

- Public self-registration and student accounts.
