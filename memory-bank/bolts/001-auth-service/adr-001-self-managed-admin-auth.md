---
bolt: 001-auth-service
created: 2026-04-26T15:56:25Z
status: accepted
superseded_by: null
---

# ADR-001: Use Self-Managed Admin Authentication for MVP

## Context

The project standards initially left authentication as TBD, but the approved MVP requires the Natyarasa Director/admin to sign in before accessing dashboard and management features. The MVP has a single admin user type and does not require student, parent, teacher, SSO, MFA, or social-login workflows.

## Decision

Implement self-managed admin email/password authentication in the FastAPI backend for MVP.

## Rationale

This keeps the MVP small, avoids introducing an external auth vendor before the product shape is stable, and keeps the authentication boundary close to the protected FastAPI management APIs. The design still uses clear interfaces so the implementation can migrate to a managed provider later if the school needs SSO, MFA, or broader account management.

### Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|-------------|------|------|--------------|
| Clerk | Polished UI and quick hosted auth | Adds vendor dependency and account model before MVP needs it | MVP only needs one protected admin workflow |
| Auth0 | Strong enterprise/SSO capability | Higher setup complexity for current scope | Enterprise SSO is not required |
| Auth.js/NextAuth | Familiar in Next.js apps | Places auth ownership closer to frontend while backend APIs still need protection | Backend-owned protected APIs are the core boundary |
| No authentication | Simplest build path | Exposes admin data and violates MVP requirements | Admin dashboard must be protected |

## Consequences

### Positive

- Keeps MVP authentication aligned with FastAPI protected API boundaries.
- Avoids external auth vendor setup during the first construction phase.
- Allows simple admin bootstrap and focused testing.

### Negative

- The project owns password hashing, credential storage, and session security.
- Future multi-role or SSO requirements may require migration.

### Risks

- **Risk**: Self-managed password auth can be implemented insecurely.
  - **Mitigation**: Use modern password hashing, secret-safe logging, user-safe errors, and security-focused tests.

## Related

- **Stories**: 001-admin-login, 002-protected-admin-session
- **Standards**: tech-stack authentication decision should be revisited after MVP if auth expands
- **Previous ADRs**: None
