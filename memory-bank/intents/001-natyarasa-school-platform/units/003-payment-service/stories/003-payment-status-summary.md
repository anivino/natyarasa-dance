---
id: 003-payment-status-summary
unit: 003-payment-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 003-payment-service
implemented: true
---

# Story: 003-payment-status-summary

## User Story

**As a** Natyarasa Director/admin
**I want** payment summaries
**So that** I can quickly see paid, pending, and overdue status from the dashboard

## Acceptance Criteria

- [ ] **Given** payment records exist, **When** summaries are requested, **Then** counts by paid, pending, and overdue are returned.
- [ ] **Given** a period filter is applied, **When** summaries are requested, **Then** results only include that period.
- [ ] **Given** no records exist, **When** summaries are requested, **Then** zero counts are returned.

## Technical Notes

Summary APIs feed dashboard cards and student details.

## Dependencies

### Requires
- 002-track-student-payments

### Enables
- 002-dashboard-summary-cards

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| No payment period selected | Use default/current period or return unfiltered summary based on design |
| Large payment list | Summary remains performant for MVP-scale data |

## Out of Scope

- Revenue forecasting.
