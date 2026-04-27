---
unit: 001-auth-service
intent: 001-natyarasa-school-platform
phase: inception
status: complete
created: 2026-04-26T15:13:20Z
updated: 2026-04-26T15:13:20Z
unit_type: backend
default_bolt_type: ddd-construction-bolt
---

# Unit Brief: Auth Service

## Purpose

Provide simple admin authentication and protect all dashboard and management APIs.

## Scope

### In Scope
- Admin login and logout.
- Session or token validation.
- Protected backend route enforcement.
- User-safe authentication errors.

### Out of Scope
- Student, parent, or teacher accounts.
- MFA, SSO, and social login.
- Full public registration.

---

## Assigned Requirements

| FR | Requirement | Priority |
|----|-------------|----------|
| FR-1 | Simple Admin Authentication | Must |

---

## Domain Concepts

### Key Entities
| Entity | Description | Attributes |
|--------|-------------|------------|
| AdminUser | Authorized Director/admin identity | id, email, password hash or provider id, active status |
| AdminSession | Authenticated admin session | id/token, admin id, expiry, revoked status |

### Key Operations
| Operation | Description | Inputs | Outputs |
|-----------|-------------|--------|---------|
| Login | Authenticate an admin | email, password or provider credentials | session |
| Logout | End an admin session | session id/token | success |
| Validate Session | Verify protected access | session id/token | admin identity or rejection |

---

## Story Summary

| Metric | Count |
|--------|-------|
| Total Stories | 2 |
| Must Have | 2 |
| Should Have | 0 |
| Could Have | 0 |

### Stories

| Story ID | Title | Priority | Status |
|----------|-------|----------|--------|
| 001-admin-login | Admin login | Must | ready |
| 002-protected-admin-session | Protected admin session | Must | ready |

---

## Dependencies

### Depends On
| Unit | Reason |
|------|--------|
| None | Foundational unit |

### Depended By
| Unit | Reason |
|------|--------|
| 002-school-operations-service | Management APIs require protected access |
| 003-payment-service | Payment APIs require protected access |
| 004-admin-ui | UI uses login/session state |

### External Dependencies
| System | Purpose | Risk |
|--------|---------|------|
| Auth/session mechanism | Implement simple admin auth | Medium |

---

## Technical Context

### Suggested Technology

FastAPI authentication endpoints with secure password hashing or an agreed provider. Persist admin/session data in PostgreSQL if self-managed auth is selected.

### Integration Points
| Integration | Type | Protocol |
|-------------|------|----------|
| Admin UI | API | REST |
| PostgreSQL | DB | SQL |

### Data Storage
| Data | Type | Volume | Retention |
|------|------|--------|-----------|
| Admin users | SQL | Low | Until deactivated |
| Sessions/tokens | SQL or secure cookie/session storage | Low | Until expiry/revocation |

---

## Constraints

- Must protect all admin dashboard and management routes.
- Must not leak internal error details on failed authentication.

---

## Success Criteria

### Functional
- [ ] Admin can log in and out.
- [ ] Protected APIs reject unauthenticated access.

### Non-Functional
- [ ] Authentication errors are user-safe.
- [ ] Secrets and credentials are never logged.

### Quality
- [ ] All acceptance criteria met.
- [ ] Unit and integration tests cover success and failure paths.

---

## Bolt Suggestions

| Bolt | Type | Stories | Objective |
|------|------|---------|-----------|
| 001-auth-service | DDD | 001-admin-login, 002-protected-admin-session | Implement simple admin authentication |
