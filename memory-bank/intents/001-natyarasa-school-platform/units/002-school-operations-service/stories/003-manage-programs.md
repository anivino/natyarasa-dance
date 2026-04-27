---
id: 003-manage-programs
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 002-school-operations-service
implemented: true
---

# Story: 003-manage-programs

## User Story

**As a** Natyarasa Director/admin
**I want** to manage program details
**So that** school offerings are organized by level, age group, and dance style

## Acceptance Criteria

- [ ] **Given** I am authenticated, **When** I create a program with required fields, **Then** it appears in the program list.
- [ ] **Given** a program exists, **When** I edit title, description, level, age group, or status, **Then** changes are saved.
- [ ] **Given** a program is archived, **When** active programs are listed, **Then** archived programs are excluded by default.

## Technical Notes

Programs can later support public display, but MVP is admin management.

## Dependencies

### Requires
- 002-protected-admin-session

### Enables
- 001-manage-classes

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Missing title | Validation error |
| Program linked to classes | Archive preserves historical links |

## Out of Scope

- Public program landing pages.
