---
intent: 001-natyarasa-school-platform
phase: inception
status: inception-complete
created: 2026-04-26T15:13:20Z
updated: 2026-04-26T15:27:31Z
---

# Requirements: Natyarasa School Platform

## Intent Overview

Build an admin-first website and school operations platform for Natyarasa School of Dance. The MVP focuses on simple authentication, a futuristic admin dashboard, class/student/program management, dance options, and payment options/tracking by student and month or term.

## Business Goals

| Goal | Success Metric | Priority |
|------|----------------|----------|
| Protect admin workflows | Dashboard and management pages reject unauthenticated access | Must |
| Give the Director/admin an operations dashboard | Admin can see class, student, payment, and program summaries from one place | Must |
| Manage school records | Admin can maintain classes, students, programs, dance options, and payment statuses | Must |
| Provide a polished experience | UI feels futuristic while remaining clear for daily administration | Must |

---

## Functional Requirements

### FR-1: Simple Admin Authentication
- **Description**: The system must allow the Natyarasa Director/admin to sign in before accessing dashboard and management features.
- **Acceptance Criteria**: Admin can access a login screen; unauthenticated users cannot access dashboard, student, class, payment, or program management pages; admin can sign out; failed login attempts show a user-safe error message.
- **Priority**: Must
- **Related Stories**: 001-admin-login, 002-protected-admin-session

### FR-2: Admin Dashboard Overview
- **Description**: The system must provide a dashboard summarizing school operations for the Director/admin.
- **Acceptance Criteria**: Dashboard shows total active students; class list or class count; payment status summary; program summary; and a polished futuristic visual direction.
- **Priority**: Must
- **Related Stories**: 001-admin-dashboard-shell, 002-dashboard-summary-cards

### FR-3: Class List Management
- **Description**: The admin must be able to view and manage dance classes.
- **Acceptance Criteria**: Admin can view classes; each class displays name, dance style/program, schedule, and student count; admin can create, edit, and archive classes.
- **Priority**: Must
- **Related Stories**: 001-manage-classes

### FR-4: Student Records
- **Description**: The admin must be able to view and manage student records.
- **Acceptance Criteria**: Admin can view students; each record includes name, contact details, assigned classes/programs, and payment status; admin can create, edit, and archive students; student counts update from active records.
- **Priority**: Must
- **Related Stories**: 002-manage-students

### FR-5: Payment Options and Tracking
- **Description**: The system must track payment options and student payment status by month or term.
- **Acceptance Criteria**: Admin can define or view payment options; record payment status per student; support monthly or term-based tracking; expose paid, pending, and overdue statuses in dashboard and student details.
- **Priority**: Must
- **Related Stories**: 001-manage-payment-options, 002-track-student-payments, 003-payment-status-summary

### FR-6: Program Details Management
- **Description**: The admin must be able to manage program details offered by the school.
- **Acceptance Criteria**: Admin can view, create, edit, and archive programs; program details include title, description, dance style, level, age group, and active status.
- **Priority**: Must
- **Related Stories**: 003-manage-programs

### FR-7: Dance Options Catalog
- **Description**: The system must capture the dance styles or dance options taught by Natyarasa.
- **Acceptance Criteria**: Admin can view, create, edit, and archive dance options; dance options can be linked to programs or classes.
- **Priority**: Should
- **Related Stories**: 004-manage-dance-options

### FR-8: Registration Baseline
- **Description**: The system must support a basic registration pathway aligned with the MVP admin workflow.
- **Acceptance Criteria**: Admin can manually create student records from registration information; public self-registration is not required for MVP; required registration data for student records is clearly defined.
- **Priority**: Should
- **Related Stories**: 005-admin-created-registration-records

---

## Non-Functional Requirements

### Performance
| Requirement | Metric | Target |
|-------------|--------|--------|
| Admin API response time | p95 latency for MVP-scale data | < 500ms |
| Dashboard rendering | Time to usable dashboard on normal broadband | < 2s after login |

### Scalability
| Requirement | Metric | Target |
|-------------|--------|--------|
| School-scale records | Active students/classes/programs | 1,000 students, 100 classes, 100 programs |

### Security
| Requirement | Standard | Notes |
|-------------|----------|-------|
| Route protection | Authenticated admin access | 100% of dashboard and management routes require login |
| User-safe errors | No internal leakage | Login/API failures must not expose stack traces or secrets |

### Reliability
| Requirement | Metric | Target |
|-------------|--------|--------|
| Data validation | Invalid record persistence | Invalid records cannot be saved |
| Payment consistency | Payment status linkage | Every payment status is tied to a student and period |

### Usability and Design
| Requirement | Metric | Target |
|-------------|--------|--------|
| Admin task access | Navigation depth | Core tasks reachable within 2-3 clicks |
| Futuristic visual design | UI consistency | Dashboard and management pages use consistent polished visual system |
| Responsive layout | Viewport behavior | No overlapping text/UI on desktop, tablet, or mobile widths |

---

## Constraints

### Technical Constraints

**Project-wide standards**: Required standards will be loaded from memory-bank standards folder by Construction Agent.

**Intent-specific constraints**:
- Simple authentication is now in MVP scope, even though project initialization originally marked authentication as TBD.
- Backend data access should remain through FastAPI, SQLAlchemy, Alembic, and PostgreSQL.
- Frontend admin UI should use Next.js and Bun.

### Business Constraints
- MVP is admin-first, focused on Director/admin workflows.
- Public website, gallery, attendance, curriculum progress, and full student self-service are deferred unless later re-scoped.

---

## Assumptions

| Assumption | Risk if Invalid | Mitigation |
|------------|-----------------|------------|
| Only the Director/admin needs login for MVP | Teacher/student workflows may be missed | Add roles during context/unit planning if needed |
| Registration can be admin-created records for MVP | Public registration may be expected earlier | Add public registration as a separate unit if required |
| Payment processing is not full online checkout yet | Payment requirements may be under-scoped | Clarify provider and checkout needs before construction |
| Attendance and curriculum are not required in MVP dashboard | Original request included them | Add as Should/Could or separate intent if needed |

---

## Open Questions

| Question | Owner | Due Date | Resolution |
|----------|-------|----------|------------|
| Should attendance be included in MVP or deferred? | User | TBD | Deferred for MVP unless re-scoped |
| Should curriculum tracking be included in MVP or deferred? | User | TBD | Deferred for MVP unless re-scoped |
| Should payments include real online checkout, or only manual tracking/options? | User | TBD | Manual tracking/options assumed for MVP |
| What authentication method should be used for simple admin auth? | User | TBD | To be decided during construction design |
