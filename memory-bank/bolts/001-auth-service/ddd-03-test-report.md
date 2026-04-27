---
unit: 001-auth-service
bolt: 001-auth-service
stage: test
status: complete
updated: 2026-04-26T16:06:03Z
---

# Test Report - Auth Service

## Test Summary

| Category | Passed | Failed | Skipped | Coverage |
|----------|--------|--------|---------|----------|
| Unit | 9 | 0 | 0 | Not measured |
| Integration | 5 | 0 | 0 | Not measured |
| Security | 5 | 0 | 0 | Not measured |
| Performance | 0 | 0 | 0 | Not measured |
| **Total** | 14 | 0 | 0 | Not measured |

## Acceptance Criteria Validation

| Story | Criteria | Status |
|-------|----------|--------|
| 001-admin-login | Valid admin credentials authenticate and create a session | ✅ |
| 001-admin-login | Invalid credentials return a user-safe error | ✅ |
| 001-admin-login | Logout revokes the active session | ✅ |
| 002-protected-admin-session | Missing session rejects protected access | ✅ |
| 002-protected-admin-session | Valid session resolves current admin | ✅ |
| 002-protected-admin-session | Expired or revoked sessions reject access | ✅ |

## Unit Tests

Command: `.venv/bin/python -m pytest backend/tests/domains/auth -q`

Result: 14 passed.

Notable tests:

1 - Password hashing verifies correct passwords and rejects wrong passwords.
2 - Password hashing uses unique salts for the same password.
3 - Session token hashing is stable and does not store raw tokens.
4 - Login creates a persisted session for a valid active admin.
5 - Login rejects invalid passwords and inactive admins.
6 - Session validation returns the current admin for valid sessions.
7 - Expired and revoked sessions are rejected.

## Integration Tests

FastAPI route tests validate:

1 - `POST /api/auth/login` returns the current admin and sets the session cookie.
2 - Invalid login returns `401 AUTH_INVALID_CREDENTIALS`.
3 - `GET /api/auth/me` requires authentication.
4 - `GET /api/auth/me` returns the current admin after login.
5 - `POST /api/auth/logout` revokes the session.

Alembic smoke test:

Command: `.venv/bin/alembic upgrade head`

Result: migration applied successfully against the default local SQLite URL.

## Security Tests

Security coverage included:

1 - Passwords are hashed and wrong passwords fail verification.
2 - Same password produces different hashes because salts are unique.
3 - Raw session token is not used as its stored hash.
4 - Unknown/invalid credentials return a user-safe auth error code.
5 - Missing, expired, and revoked sessions reject protected access.

## Performance Tests

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Response Time (p95) | < 500ms for MVP-scale data | Not measured | Not run |
| Throughput | Not specified for MVP | Not measured | Not run |

Performance testing is deferred until more backend units and realistic data volume exist. The design uses indexed session token lookup.

## Coverage Report

Coverage tooling is not configured yet. The test suite exercises the auth service, password/session helpers, and FastAPI auth routes.

## Issues Found

| Issue | Severity | Status |
|-------|----------|--------|
| Strict email validation rejects `.test` domains in route tests | Low | Fixed by using `example.com` test addresses |
| SQLite returns naive datetimes despite timezone-aware model fields | Medium | Fixed by normalizing expiry comparison in `AdminSession.is_valid_at` |
| In-memory SQLite route tests used separate connections | Medium | Fixed by using `StaticPool` in route test fixture |

## Verification Commands

1 - `.venv/bin/python -m pytest backend/tests/domains/auth -q` → 14 passed
2 - `.venv/bin/ruff check backend/app/domains/auth backend/tests/domains/auth` → all checks passed
3 - `.venv/bin/alembic upgrade head` → migration applied successfully

## Ready for Operations

- [x] All acceptance criteria met
- [ ] Code coverage > 80% measured
- [x] No critical/high severity issues open
- [ ] Performance targets measured
- [x] Security tests passing
