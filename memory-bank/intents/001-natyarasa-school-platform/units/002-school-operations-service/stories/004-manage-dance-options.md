---
id: 004-manage-dance-options
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
status: complete
priority: should
created: 2026-04-26T15:13:20Z
assigned_bolt: 002-school-operations-service
implemented: true
---

# Story: 004-manage-dance-options

## User Story

**As a** Natyarasa Director/admin
**I want** to manage dance options taught by the school
**So that** classes and programs can reference accurate dance styles

## Acceptance Criteria

- [ ] **Given** I am authenticated, **When** I create a dance option, **Then** it can be linked to classes or programs.
- [ ] **Given** a dance option exists, **When** I edit or archive it, **Then** changes are saved.
- [ ] **Given** active options exist, **When** class/program forms load, **Then** active options are available for selection.

## Technical Notes

Dance options are reusable catalog records.

## Dependencies

### Requires
- 002-protected-admin-session

### Enables
- 003-manage-programs
- 001-manage-classes

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Duplicate option name | Prevent or warn based on design decision |
| Archived option is linked | Preserve existing references |

## Out of Scope

- Gallery/media per dance option.
