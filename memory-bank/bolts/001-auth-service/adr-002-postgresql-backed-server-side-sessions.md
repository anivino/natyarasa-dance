---
bolt: 001-auth-service
created: 2026-04-26T15:56:25Z
status: accepted
superseded_by: null
---

# ADR-002: Use PostgreSQL-Backed Server-Side Sessions

## Context

The auth design needs protected admin pages and APIs, logout, session expiry, and a simple integration path between Next.js and FastAPI. PostgreSQL is already the chosen system of record, and MVP traffic is expected to be school-scale rather than high-volume consumer traffic.

## Decision

Use server-side admin sessions stored in PostgreSQL and expose the raw session token only through a secure HTTP-only cookie.

## Rationale

Server-side sessions make logout and revocation straightforward, keep raw session tokens out of persistent storage, and avoid JWT revocation complexity. PostgreSQL is already part of the stack, so this avoids adding Redis or a separate session store before scale requires it. The repository boundary allows the session store to move later without changing protected route behavior.

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Stateless JWT access tokens | No database lookup for each request | Harder immediate revocation and logout semantics | Admin logout/revocation should be deterministic |
| Redis-backed sessions | Fast and purpose-built for sessions | Adds infrastructure before MVP needs it | PostgreSQL is sufficient for school-scale MVP |
| Frontend-only auth state | Easy UI state management | Does not protect backend APIs reliably | Backend APIs must enforce access independently |

## Consequences

### Positive

- Logout can revoke a session immediately.
- Protected API dependency has one consistent validation path.
- Session lookup can be indexed and tested with normal SQLAlchemy repositories.

### Negative

- Each protected request requires a database-backed validation step.
- Session cleanup is needed for expired records.

### Risks

- **Risk**: Database session lookup becomes a bottleneck if usage grows.
  - **Mitigation**: Index `session_token_hash`, keep session rows compact, and move session storage behind the repository boundary if scale changes.

## Related

- **Stories**: 001-admin-login, 002-protected-admin-session
- **Standards**: data-stack PostgreSQL and coding-standards API-first error handling
- **Previous ADRs**: ADR-001
