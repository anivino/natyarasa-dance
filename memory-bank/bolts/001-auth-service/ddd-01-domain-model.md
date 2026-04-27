---
stage: model
bolt: 001-auth-service
created: 2026-04-26T15:40:00Z
---

## Static Model: 001-auth-service

### Entities

1 - **AdminUser**: Authorized person who can access Natyarasa admin workflows.
   - Properties: `id`, `email`, `password_hash`, `display_name`, `is_active`, `created_at`, `updated_at`, `last_login_at`
   - Business rules:
     - Email must be unique and normalized.
     - Inactive admins cannot authenticate.
     - Password material is never stored in plain text.
     - MVP supports one or more admin users, but no role hierarchy.

2 - **AdminSession**: Authenticated session for an admin user.
   - Properties: `id`, `admin_user_id`, `session_token_hash`, `expires_at`, `revoked_at`, `created_at`, `last_seen_at`
   - Business rules:
     - A session belongs to exactly one admin user.
     - Expired or revoked sessions cannot authorize protected access.
     - Session token values are not stored directly; only a secure hash is persisted if server-side session storage is used.
     - Logout revokes the active session.

### Value Objects

1 - **EmailAddress**: Normalized admin email address.
   - Properties: `value`
   - Constraints:
     - Must be syntactically valid.
     - Must be stored lowercase/normalized for uniqueness checks.

2 - **PasswordSecret**: Plain credential submitted during login.
   - Properties: `value`
   - Constraints:
     - Exists only at authentication boundary.
     - Must not be logged, persisted, or returned.

3 - **PasswordHash**: Stored password verifier.
   - Properties: `algorithm`, `hash`
   - Constraints:
     - Created only by password hashing service.
     - Compared through a constant-time verification operation.

4 - **SessionToken**: Bearer value used to identify a session.
   - Properties: `value`, `expires_at`
   - Constraints:
     - Must be high entropy.
     - Raw value is only returned on creation and never exposed afterward.

5 - **AuthFailureReason**: Controlled reason for rejected authentication.
   - Properties: `code`
   - Allowed values:
     - `invalid_credentials`
     - `inactive_admin`
     - `expired_session`
     - `revoked_session`
     - `missing_session`
   - Constraints:
     - Public API responses must use user-safe messages and avoid confirming account existence.

### Aggregates

1 - **AdminUser Aggregate**
   - Root: `AdminUser`
   - Members: `EmailAddress`, `PasswordHash`
   - Invariants:
     - Admin email is unique.
     - Active status gates login.
     - Password hash can be changed only through a credential update operation.

2 - **AdminSession Aggregate**
   - Root: `AdminSession`
   - Members: `SessionToken`
   - Invariants:
     - Session must reference an active admin user.
     - Session is valid only when not expired and not revoked.
     - Revoked sessions remain invalid permanently.

### Domain Events

1 - **AdminLoginSucceeded**
   - Trigger: Valid admin credentials produce a new authenticated session.
   - Payload: `admin_user_id`, `session_id`, `occurred_at`
   - Notes: Do not include password or raw token.

2 - **AdminLoginFailed**
   - Trigger: Login attempt fails validation or credential verification.
   - Payload: `email_hash_or_redacted_email`, `failure_reason`, `occurred_at`
   - Notes: Event payload must avoid secrets and unnecessary personal data.

3 - **AdminSessionCreated**
   - Trigger: New session is issued.
   - Payload: `admin_user_id`, `session_id`, `expires_at`, `occurred_at`

4 - **AdminSessionRevoked**
   - Trigger: Admin logs out or session is administratively invalidated.
   - Payload: `admin_user_id`, `session_id`, `revoked_at`

5 - **ProtectedAccessRejected**
   - Trigger: Protected route/API receives missing, expired, revoked, or invalid session.
   - Payload: `failure_reason`, `path_or_resource`, `occurred_at`

### Domain Services

1 - **AuthenticationService**
   - Operations:
     - `authenticate(email: EmailAddress, password: PasswordSecret) -> AdminSession`
     - `logout(session_token: SessionToken) -> None`
   - Dependencies:
     - `AdminUserRepository`
     - `AdminSessionRepository`
     - `PasswordHasher`
     - `SessionTokenGenerator`
     - `Clock`
   - Rules:
     - Return the same user-safe failure for unknown email and wrong password.
     - Update `last_login_at` only on successful login.

2 - **SessionValidationService**
   - Operations:
     - `validate(session_token: SessionToken) -> AdminUser`
   - Dependencies:
     - `AdminSessionRepository`
     - `AdminUserRepository`
     - `Clock`
   - Rules:
     - Reject missing, unknown, expired, revoked, or inactive-admin sessions.
     - Record `last_seen_at` only for valid sessions if needed.

3 - **PasswordHashingService**
   - Operations:
     - `hash(password: PasswordSecret) -> PasswordHash`
     - `verify(password: PasswordSecret, password_hash: PasswordHash) -> bool`
   - Dependencies:
     - Password hashing implementation selected during technical design.
   - Rules:
     - Must use a modern password hashing algorithm.
     - Must not log or expose password secrets.

### Repository Interfaces

1 - **AdminUserRepository**
   - Entity: `AdminUser`
   - Methods:
     - `get_by_id(admin_user_id) -> AdminUser | None`
     - `get_by_email(email: EmailAddress) -> AdminUser | None`
     - `save(admin_user: AdminUser) -> AdminUser`
     - `email_exists(email: EmailAddress) -> bool`

2 - **AdminSessionRepository**
   - Entity: `AdminSession`
   - Methods:
     - `create(session: AdminSession) -> AdminSession`
     - `get_by_token_hash(token_hash: str) -> AdminSession | None`
     - `revoke(session_id, revoked_at) -> AdminSession`
     - `delete_expired(before) -> int`

### Ubiquitous Language

1 - **Admin**: Natyarasa Director/admin authorized to use the MVP dashboard.
2 - **Login**: Operation that verifies admin credentials and creates a valid session.
3 - **Logout**: Operation that revokes the active admin session.
4 - **Session**: Time-bound proof that an admin is authenticated.
5 - **Protected Route**: API or page that requires a valid admin session.
6 - **User-safe Error**: Error message that helps the admin recover without exposing internals or confirming sensitive details.
7 - **Inactive Admin**: Admin account retained in the system but not allowed to authenticate.
8 - **Token Hash**: Stored one-way representation of a session token, used to validate sessions without persisting raw tokens.

### Story Coverage

1 - **001-admin-login**
   - Covered by `AdminUser`, `EmailAddress`, `PasswordSecret`, `PasswordHash`, `AuthenticationService`, `AdminUserRepository`, and login events.

2 - **002-protected-admin-session**
   - Covered by `AdminSession`, `SessionToken`, `SessionValidationService`, `AdminSessionRepository`, and protected access rejection events.
