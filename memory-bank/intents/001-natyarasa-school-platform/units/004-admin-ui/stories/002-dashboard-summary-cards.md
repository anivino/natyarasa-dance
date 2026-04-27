---
id: 002-dashboard-summary-cards
unit: 004-admin-ui
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 004-admin-ui
implemented: true
---

# Story: 002-dashboard-summary-cards

## User Story

**As a** Natyarasa Director/admin
**I want** dashboard summary cards
**So that** I can see class, student, payment, and program status at a glance

## Acceptance Criteria

- [ ] **Given** dashboard data exists, **When** I open the dashboard, **Then** I see active student, class, payment, and program summaries.
- [ ] **Given** a summary API returns no records, **When** the dashboard renders, **Then** the UI shows empty-state values cleanly.
- [ ] **Given** a summary card is shown, **When** I activate it, **Then** I can navigate to the relevant management screen.

## Technical Notes

Cards should follow the futuristic visual direction without reducing scanability.

## Dependencies

### Requires
- 001-admin-dashboard-shell
- 003-payment-status-summary

### Enables
- 004-responsive-futuristic-design

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| API loading | Show stable loading state |
| API failure | Show user-safe error state |

## Out of Scope

- Advanced analytics.
