# Coding Standards

## Overview

The project uses automated formatting, balanced-strict linting, feature/domain-oriented organization, and focused tests for critical paths and public APIs. Standards are chosen to work well across the Next.js frontend and FastAPI backend.

## Code Formatting

**Tool**: Prettier for TypeScript; Ruff format with Black-compatible formatting for Python

**Key Settings**:

- TypeScript formatting: Prettier defaults unless the project later adds explicit overrides
- Python formatting: Ruff formatter with Black-compatible output
- Line length: tool defaults unless a project config overrides them

**Enforcement**: Formatting should be checked in CI. Local editor formatting on save is recommended.

## Linting

**Tool**: ESLint for TypeScript; Ruff for Python
**Base Config**: TypeScript recommended/strict rules; Ruff recommended rules for Python
**Strictness**: balanced-strict

**Key Rules**:

- TypeScript `strict: true`: required to keep API and UI integration explicit
- Avoid `any`: use specific types or `unknown` with narrowing
- Unused variables/imports: CI-blocking error
- Ruff violations: CI-blocking error unless explicitly ignored with rationale
- No commented-out code: remove dead code instead of preserving it in comments
- No secrets, tokens, or credentials in source files

## Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| TypeScript variables/functions | camelCase | `userName`, `getUserById` |
| TypeScript classes/types/interfaces | PascalCase | `UserService`, `ApiResponse` |
| React components | PascalCase | `UserProfile` |
| React hooks | camelCase with `use` prefix | `useAuthState` |
| TypeScript constants | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| Python variables/functions/modules | snake_case | `user_name`, `get_user_by_id` |
| Python classes | PascalCase | `UserService` |
| Python constants | UPPER_SNAKE_CASE | `MAX_RETRIES` |

**File Naming**:

- React components: PascalCase, for example `UserProfile.tsx`
- TypeScript utilities: kebab-case, for example `date-utils.ts`
- Python modules: snake_case, for example `user_service.py`
- Tests: match the subject name with `.test.ts`, `.test.tsx`, or `test_*.py`

## File Organization

**Pattern**: feature-oriented frontend and domain/service/repository backend

**Structure**:

```text
frontend/
  app/
  features/
    feature-name/
      components/
      hooks/
      api/
      types.ts
  shared/
    components/
    utils/

backend/
  app/
    domains/
      domain_name/
        models.py
        schemas.py
        service.py
        repository.py
        routes.py
    core/
    db/
  tests/
```

**Conventions**:

- Tests: co-locate frontend tests where practical; keep backend tests under `backend/tests/`
- Types: co-locate feature-specific TypeScript types; use shared type modules only for cross-feature contracts
- Index files: use sparingly for stable public module boundaries, not as blanket barrel exports
- API contracts: keep request and response schemas explicit at the FastAPI boundary

## Testing Strategy

**Framework**: Vitest + Testing Library for frontend; pytest for backend; Playwright for critical E2E flows
**Coverage Target**: Critical paths and public APIs must be tested. Numeric coverage targets can be added later once the codebase has enough baseline functionality.

**Test Types**:

| Type | Tool | When to Use |
|------|------|-------------|
| Frontend unit/component | Vitest + Testing Library | Components, hooks, and frontend behavior with meaningful branching |
| Backend unit/integration | pytest | Domain services, repositories, API routes, validation, and database behavior |
| End-to-end | Playwright | Critical user journeys that must keep working across frontend and backend |

**Conventions**:

- Test naming: describe the observable behavior being verified
- Test structure: Arrange, Act, Assert
- Mock strategy: mock external services and unstable boundaries; avoid mocking internal logic that should be tested directly
- Assertions: prefer behavior and contract assertions over implementation details

## Error Handling

**Pattern**: API-first structured errors

**Custom Errors**: Use domain-specific exceptions for expected business failures in backend service/domain code. Normalize them at the FastAPI boundary.

**API Errors**: FastAPI endpoints should return structured error responses with an appropriate HTTP status, stable error code, and user-safe message. Stack traces and internal details must not be exposed to clients.

Frontend code should handle typed API error responses and present user-safe messages. React error boundaries should be used for UI-level failures that cannot be handled locally.

## Logging

**Tool**: Python structured logging for FastAPI
**Format**: structured logs in production; readable local output is acceptable for development

**Levels**:

| Level | Usage |
|-------|-------|
| debug | Detailed technical information for local development or targeted troubleshooting |
| info | Significant application events and request lifecycle milestones |
| warn | Unexpected but handled conditions |
| error | Failed operations requiring attention |

**Rules**:

- Always log: backend errors with context, API request IDs, significant business events, and operational failures
- Never log: passwords, tokens, API keys, credentials, or sensitive personal data
- Include request/correlation IDs for backend request handling where practical
- Frontend logging should be minimal and should not expose sensitive data
