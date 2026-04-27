---
id: 002-manage-students
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 002-school-operations-service
implemented: true
---

# Story: 002-manage-students

## User Story

**As a** Natyarasa Director/admin
**I want** to manage student records
**So that** I can track active students and their class/program assignments

## Acceptance Criteria

- [ ] **Given** I am authenticated, **When** I create a valid student, **Then** the student appears in the student list.
- [ ] **Given** a student exists, **When** I update contact or assignment details, **Then** the record is saved.
- [ ] **Given** active students exist, **When** the dashboard requests student counts, **Then** counts reflect active records.

## Technical Notes

Student records include name, contact details, assignments, and active/archive status.

## Dependencies

### Requires
- 001-manage-classes

### Enables
- 005-admin-created-registration-records

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Missing student name | Validation error |
| Duplicate student name | Allowed if contact details differ |

## Out of Scope

- Student portal account creation.
