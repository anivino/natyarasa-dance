---
id: 001-admin-dashboard-shell
unit: 004-admin-ui
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 004-admin-ui
implemented: true
---

# Story: 001-admin-dashboard-shell

## User Story

**As a** Natyarasa Director/admin
**I want** a protected admin shell with navigation
**So that** I can access daily school management areas quickly

## Acceptance Criteria

- [ ] **Given** I am unauthenticated, **When** I open an admin page, **Then** I am redirected to login.
- [ ] **Given** I am authenticated, **When** I open the dashboard, **Then** I see navigation for dashboard, classes, students, payments, and programs.
- [ ] **Given** I use the navigation, **When** I choose a section, **Then** the correct admin screen opens.

## Technical Notes

Admin shell should make common tasks reachable within 2-3 clicks.

## Dependencies

### Requires
- 001-admin-login
- 002-protected-admin-session

### Enables
- 002-dashboard-summary-cards
- 003-management-screens

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Session expires during navigation | Redirect or prompt login |
| Small viewport | Navigation remains usable |

## Out of Scope

- Public website navigation.
