---
unit: 002-school-operations-service
intent: 001-natyarasa-school-platform
phase: inception
status: ready
created: 2026-04-26T15:13:20Z
updated: 2026-04-26T15:13:20Z
unit_type: backend
default_bolt_type: ddd-construction-bolt
---

# Unit Brief: School Operations Service

## Purpose

Manage school operational records for students, classes, programs, dance options, and admin-created registration records.

## Scope

### In Scope
- Class CRUD/archive.
- Student CRUD/archive and active student counts.
- Program CRUD/archive.
- Dance option CRUD/archive and linking to programs/classes.
- Admin-created registration record baseline.

### Out of Scope
- Payment tracking implementation.
- Attendance and curriculum tracking.
- Public self-registration.

---

## Assigned Requirements

| FR | Requirement | Priority |
|----|-------------|----------|
| FR-3 | Class List Management | Must |
| FR-4 | Student Records | Must |
| FR-6 | Program Details Management | Must |
| FR-7 | Dance Options Catalog | Should |
| FR-8 | Registration Baseline | Should |

---

## Domain Concepts

### Key Entities
| Entity | Description | Attributes |
|--------|-------------|------------|
| Student | Person enrolled or registered with the school | id, name, contact details, active status |
| Class | Scheduled dance class | id, name, schedule, capacity, program, dance option |
| Program | Structured school offering | id, title, description, level, age group, active status |
| DanceOption | Dance style taught | id, name, description, active status |

### Key Operations
| Operation | Description | Inputs | Outputs |
|-----------|-------------|--------|---------|
| Manage Student | Create, edit, archive, list students | student data | student record |
| Manage Class | Create, edit, archive, list classes | class data | class record |
| Manage Program | Create, edit, archive, list programs | program data | program record |
| Manage Dance Option | Create, edit, archive, list dance options | dance option data | dance option record |

---

## Story Summary

| Metric | Count |
|--------|-------|
| Total Stories | 5 |
| Must Have | 3 |
| Should Have | 2 |
| Could Have | 0 |

### Stories

| Story ID | Title | Priority | Status |
|----------|-------|----------|--------|
| 001-manage-classes | Manage classes | Must | ready |
| 002-manage-students | Manage students | Must | ready |
| 003-manage-programs | Manage programs | Must | ready |
| 004-manage-dance-options | Manage dance options | Should | ready |
| 005-admin-created-registration-records | Admin-created registration records | Should | ready |

---

## Dependencies

### Depends On
| Unit | Reason |
|------|--------|
| 001-auth-service | APIs require protected admin access |

### Depended By
| Unit | Reason |
|------|--------|
| 003-payment-service | Payment records need student references |
| 004-admin-ui | UI displays and manages operational records |

### External Dependencies
| System | Purpose | Risk |
|--------|---------|------|
| PostgreSQL | Store operational records | Low |

---

## Technical Context

### Suggested Technology

FastAPI routers/services/repositories using SQLAlchemy models and Alembic migrations.

### Integration Points
| Integration | Type | Protocol |
|-------------|------|----------|
| Auth Service | API/middleware | Internal backend dependency |
| Admin UI | API | REST |
| PostgreSQL | DB | SQL |

### Data Storage
| Data | Type | Volume | Retention |
|------|------|--------|-----------|
| Students/classes/programs/dance options | SQL | School-scale | Until archived/deleted by policy |

---

## Constraints

- Archive records instead of destructive deletion for operational data.
- Validate required fields before persistence.

---

## Success Criteria

### Functional
- [ ] Admin can manage classes, students, programs, and dance options.
- [ ] Student counts derive from active student records.

### Non-Functional
- [ ] MVP-scale API p95 latency remains under 500ms.
- [ ] Invalid records cannot be saved.

### Quality
- [ ] All acceptance criteria met.
- [ ] Unit and integration tests cover CRUD/archive behavior.

---

## Bolt Suggestions

| Bolt | Type | Stories | Objective |
|------|------|---------|-----------|
| 002-school-operations-service | DDD | 001-005 | Implement core school operations |
