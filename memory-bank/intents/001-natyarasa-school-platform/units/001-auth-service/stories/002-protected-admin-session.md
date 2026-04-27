---
id: 002-protected-admin-session
unit: 001-auth-service
intent: 001-natyarasa-school-platform
status: complete
priority: must
created: 2026-04-26T15:13:20Z
assigned_bolt: 001-auth-service
implemented: true
---

# Story: 002-protected-admin-session

## User Story

**As a** Natyarasa Director/admin
**I want** management pages and APIs protected by my session
**So that** school data is not exposed publicly

## Acceptance Criteria

- [ ] **Given** I am unauthenticated, **When** I request a protected API, **Then** the request is rejected.
- [ ] **Given** I am unauthenticated, **When** I navigate to the dashboard, **Then** I am redirected to login.
- [ ] **Given** I have a valid session, **When** I access dashboard resources, **Then** access is allowed.

## Technical Notes

Apply protection consistently to dashboard, student, class, payment, and program management routes.

## Dependencies

### Requires
- 001-admin-login

### Enables
- All protected management stories

## Edge Cases

| Scenario | Expected Behavior |
|----------|-------------------|
| Expired session | Redirect/reject with user-safe message |
| Tampered session | Reject access |

## Out of Scope

- Role-based authorization beyond admin.
