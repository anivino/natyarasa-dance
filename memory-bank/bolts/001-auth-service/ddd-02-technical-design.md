---
unit: 001-auth-service
bolt: 001-auth-service
stage: design
status: complete
updated: 2026-04-26T15:54:06Z
---

# Technical Design - Auth Service

## Architecture Pattern

Use a clean layered FastAPI backend design:

1 - **Presentation layer**: FastAPI routes, request/response schemas, cookie/session handling, dependency for protected admin access.
2 - **Application layer**: Login, logout, and session validation use cases.
3 - **Domain layer**: Admin user/session entities, value objects, domain errors, and service interfaces.
4 - **Infrastructure layer**: SQLAlchemy repositories, password hashing implementation, session token generation, and clock adapter.

This pattern keeps domain rules independent from FastAPI and SQLAlchemy while matching the project standard of FastAPI, PostgreSQL, SQLAlchemy, and Alembic.

## Layer Structure

```text
backend/
  app/
    domains/
      auth/
        models.py          # SQLAlchemy persistence models
        schemas.py         # Pydantic request/response schemas
        service.py         # Application use cases
        repository.py      # Repository interfaces + SQLAlchemy implementations
        routes.py          # FastAPI auth endpoints
        dependencies.py    # get_current_admin dependency
        security.py        # hashing/token helpers
```

## API Design

1 - **POST `/api/auth/login`**
   - Request: `{ "email": "admin@example.com", "password": "secret" }`
   - Response: `{ "admin": { "id": "...", "email": "...", "displayName": "..." } }`
   - Side effect: Issues secure HTTP-only session cookie.
   - Error responses:
     - `401 AUTH_INVALID_CREDENTIALS` for invalid email/password or inactive admin.
     - `422 VALIDATION_ERROR` for malformed request data.

2 - **POST `/api/auth/logout`**
   - Request: no body; uses current session cookie.
   - Response: `{ "ok": true }`
   - Side effect: Revokes server-side session and clears cookie.
   - Error responses:
     - `401 AUTH_REQUIRED` if no valid session exists.

3 - **GET `/api/auth/me`**
   - Request: no body; uses current session cookie.
   - Response: `{ "admin": { "id": "...", "email": "...", "displayName": "..." } }`
   - Error responses:
     - `401 AUTH_REQUIRED` if session is missing, expired, revoked, or invalid.

4 - **Protected route dependency**
   - Interface: `get_current_admin(session_cookie) -> AdminUser`
   - Used by school operations and payment routers.
   - Behavior: raises normalized `401 AUTH_REQUIRED` on any invalid session condition.

## Data Persistence

1 - **`admin_users`**
   - Columns:
     - `id`: UUID primary key
     - `email`: normalized unique text
     - `password_hash`: text
     - `display_name`: text
     - `is_active`: boolean
     - `created_at`: timestamp with timezone
     - `updated_at`: timestamp with timezone
     - `last_login_at`: timestamp with timezone, nullable
   - Relationships:
     - One admin user has many admin sessions.

2 - **`admin_sessions`**
   - Columns:
     - `id`: UUID primary key
     - `admin_user_id`: foreign key to `admin_users.id`
     - `session_token_hash`: unique text
     - `expires_at`: timestamp with timezone
     - `revoked_at`: timestamp with timezone, nullable
     - `created_at`: timestamp with timezone
     - `last_seen_at`: timestamp with timezone, nullable
   - Relationships:
     - Each session belongs to one admin user.
   - Indexes:
     - Unique index on `session_token_hash`
     - Index on `admin_user_id`
     - Index on `expires_at` for cleanup

## Security Design

1 - **Authentication**
   - Use self-managed admin email/password for MVP.
   - Passwords are hashed with a modern password hashing function selected during implementation.
   - Unknown email, wrong password, and inactive admin all return the same user-safe invalid credentials response.

2 - **Session management**
   - Use server-side sessions with a high-entropy random token.
   - Store only `session_token_hash` in PostgreSQL.
   - Return raw token only as a secure HTTP-only cookie.
   - Cookie flags:
     - `HttpOnly`
     - `Secure` outside local development
     - `SameSite=Lax`
     - bounded `Max-Age` aligned with `expires_at`

3 - **Authorization**
   - MVP has a single admin access level.
   - Protected APIs require a valid current admin session.
   - Role-based authorization is deferred.

4 - **Data protection**
   - Never log passwords, raw session tokens, password hashes, cookies, or authorization headers.
   - Error responses do not expose stack traces, account existence, or internal auth details.

## NFR Implementation

1 - **Performance**
   - Session validation performs indexed lookup by `session_token_hash`.
   - `/api/auth/me` returns only compact admin profile data.
   - Expired sessions can be cleaned up periodically.

2 - **Scalability**
   - Server-side sessions are stored in PostgreSQL for MVP simplicity.
   - If session volume grows, the repository boundary allows replacing session storage with Redis or another store later.

3 - **Reliability**
   - Login creates session in a database transaction.
   - Logout is idempotent from the user perspective.
   - Expired/revoked session checks are deterministic.

4 - **Usability**
   - Login failures return a consistent user-safe message.
   - Authenticated admin identity is available through `/api/auth/me` for frontend session hydration.

## Error Handling

1 - **Invalid credentials**
   - Code: `AUTH_INVALID_CREDENTIALS`
   - Status: `401`
   - Response: `{ "error": { "code": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password." } }`

2 - **Authentication required**
   - Code: `AUTH_REQUIRED`
   - Status: `401`
   - Response: `{ "error": { "code": "AUTH_REQUIRED", "message": "Please sign in to continue." } }`

3 - **Inactive admin**
   - Public code: `AUTH_INVALID_CREDENTIALS`
   - Status: `401`
   - Response: same as invalid credentials to avoid account status disclosure.

4 - **Validation error**
   - Code: `VALIDATION_ERROR`
   - Status: `422`
   - Response: FastAPI/Pydantic validation shape normalized if project-level API conventions are later added.

5 - **Unexpected auth failure**
   - Code: `AUTH_INTERNAL_ERROR`
   - Status: `500`
   - Response: `{ "error": { "code": "AUTH_INTERNAL_ERROR", "message": "Authentication is temporarily unavailable." } }`
   - Logging: include request ID and safe context only.

## External Dependencies

1 - **PostgreSQL**
   - Purpose: Persist admin users and server-side sessions.
   - Integration: SQLAlchemy repositories and Alembic migrations.

2 - **Password hashing library**
   - Purpose: Hash and verify admin passwords.
   - Integration: infrastructure adapter behind password hashing service interface.
   - Selection: choose implementation during coding based on project dependencies.

3 - **Session token generator**
   - Purpose: Generate high-entropy session tokens.
   - Integration: standard secure random implementation behind token generator interface.

## Implementation Plan

1 - Create auth domain package under `backend/app/domains/auth/`.
2 - Add SQLAlchemy models for `admin_users` and `admin_sessions`.
3 - Add Alembic migration for auth tables and indexes.
4 - Add Pydantic schemas for login request and admin response.
5 - Implement repositories for admin users and sessions.
6 - Implement password hashing and token helper adapters.
7 - Implement login, logout, and session validation use cases.
8 - Implement FastAPI routes and `get_current_admin` dependency.
9 - Add structured, secret-safe logging around auth failures and protected access rejection.
10 - Wire auth router into the FastAPI app when app scaffold exists.

## Acceptance Criteria Coverage

1 - **001-admin-login**
   - Login endpoint supports valid credentials.
   - Failed login returns user-safe error.
   - Logout endpoint revokes session and clears cookie.

2 - **002-protected-admin-session**
   - Protected dependency rejects unauthenticated, expired, revoked, or invalid sessions.
   - Valid sessions resolve to current admin.
   - Dashboard and management APIs can use the same dependency.
