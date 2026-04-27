---
id: 001-manage-classes
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 002-school-operations-service
implemented: true
---

# Story: 001-manage-classes

## User Story

**As a** Natyarasa Director/admin
**I want** to create, edit, list, and archive dance classes
**So that** the school schedule and class offerings stay current

## Acceptance Criteria

- [ ] **Given** I am authenticated, **When** I create a valid class, **Then** it appears in the class list.
- [ ] **Given** a class exists, **When** I edit details, **Then** the updated details are saved.
- [ ] **Given** a class is no longer active, **When** I archive it, **Then** it no longer counts as active.

## Technical Notes

Class details include name, schedule, program or dance style, and active/archive status.

## Dependencies

### Requires
- 002-protected-admin-session

### Enables
- 002-manage-students

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Missing class name | Validation error |
| Archived class has students | Archive allowed but student assignments remain visible |

## Out of Scope

- Attendance tracking.
