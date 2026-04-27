---
id: 002-school-operations-service
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
type: ddd-construction-bolt
status: complete
stories:
  - 001-manage-classes
  - 002-manage-students
  - 003-manage-programs
  - 004-manage-dance-options
  - 005-admin-created-registration-records
created: 2026-04-26T15:13:20Z
started: 2026-04-26T17:49:35Z
completed: 2026-04-26T18:07:04Z
current_stage: null
stages_completed:
  - name: domain-model
    completed: 2026-04-26T17:52:04Z
    artifact: ddd-01-domain-model.md
  - name: technical-design
    completed: 2026-04-26T17:53:56Z
    artifact: ddd-02-technical-design.md
  - name: adr-analysis
    completed: 2026-04-26T17:56:12Z
    artifact: adr-003-archive-operational-records.md
  - name: implement
    completed: 2026-04-26T18:04:51Z
    artifact: backend/app/domains/school_operations/, backend/alembic/versions/20260426_1756_create_school_operations_tables.py
  - name: test
    completed: 2026-04-26T18:07:04Z
    artifact: ddd-03-test-report.md

requires_bolts:
  - 001-auth-service
enables_bolts:
  - 003-payment-service
requires_units:
  - 001-auth-service
blocks: true

complexity:
  avg_complexity: 2
  avg_uncertainty: 1
  max_dependencies: 2
  testing_scope: 2
---

# Bolt: 002-school-operations-service

## Overview

Implement the backend domain for school operational records.

## Objective

Provide protected APIs and persistence for classes, students, programs, dance options, and admin-created registration records.

## Stories Included

- **001-manage-classes**: Manage classes (Must)
- **002-manage-students**: Manage students (Must)
- **003-manage-programs**: Manage programs (Must)
- **004-manage-dance-options**: Manage dance options (Should)
- **005-admin-created-registration-records**: Admin-created registration records (Should)

## Bolt Type

**Type**: ddd-construction-bolt
**Definition**: `.specsmd/aidlc/templates/construction/bolt-types/ddd-construction-bolt.md`

## Stages

- [ ] **1. Domain Model**: Pending -> `ddd-01-domain-model.md`
- [ ] **2. Technical Design**: Pending -> `ddd-02-technical-design.md`
- [ ] **3. ADR Analysis**: Pending -> decision index updates if needed
- [ ] **4. Implement**: Pending -> backend operations code
- [ ] **5. Test**: Pending -> `ddd-03-test-report.md`

## Dependencies

### Requires
- 001-auth-service

### Enables
- 003-payment-service

## Success Criteria

- [ ] CRUD/archive APIs work for school operations.
- [ ] Active student counts derive from records.
- [ ] Validation prevents invalid saves.
