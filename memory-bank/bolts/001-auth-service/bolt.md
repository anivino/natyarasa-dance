---
id: 001-auth-service
unit: 001-auth-service
intent: 001-natyarasa-school-platform
type: ddd-construction-bolt
status: complete
stories:
  - 001-admin-login
  - 002-protected-admin-session
created: 2026-04-26T15:13:20Z
started: 2026-04-26T15:40:00Z
completed: "2026-04-26T17:44:29Z"
current_stage: null
stages_completed:
  - name: domain-model
    completed: 2026-04-26T15:40:45Z
    artifact: ddd-01-domain-model.md
  - name: technical-design
    completed: 2026-04-26T15:54:52Z
    artifact: ddd-02-technical-design.md
  - name: adr-analysis
    completed: 2026-04-26T15:57:05Z
    artifact: adr-001-self-managed-admin-auth.md, adr-002-postgresql-backed-server-side-sessions.md
  - name: implement
    completed: 2026-04-26T15:59:57Z
    artifact: backend/app/domains/auth/, backend/alembic/versions/20260426_1554_create_auth_tables.py
  - name: test
    completed: 2026-04-26T16:06:03Z
    artifact: ddd-03-test-report.md
requires_bolts: []
enables_bolts:
  - 002-school-operations-service
requires_units: []
blocks: false
complexity:
  avg_complexity: 2
  avg_uncertainty: 2
  max_dependencies: 1
  testing_scope: 2
---

# Bolt: 001-auth-service

## Overview

Implement simple admin authentication for the Natyarasa School Platform.

## Objective

Provide admin login, logout, session validation, and protected backend access.

## Stories Included

- **001-admin-login**: Admin login (Must)
- **002-protected-admin-session**: Protected admin session (Must)

## Bolt Type

**Type**: ddd-construction-bolt
**Definition**: `.specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md`

## Stages

- [ ] **1. Domain Model**: Pending -> `ddd-01-domain-model.md`
- [ ] **2. Technical Design**: Pending -> `ddd-02-technical-design.md`
- [ ] **3. ADR Analysis**: Pending -> decision index updates if needed
- [ ] **4. Implement**: Pending -> backend auth code
- [ ] **5. Test**: Pending -> `ddd-03-test-report.md`

## Dependencies

### Requires
- None

### Enables
- 002-school-operations-service

## Success Criteria

- [ ] Admin login/logout works.
- [ ] Protected routes reject unauthenticated access.
- [ ] Tests cover success and failure paths.
