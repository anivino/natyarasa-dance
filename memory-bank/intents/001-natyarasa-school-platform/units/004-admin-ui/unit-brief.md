---
unit: 004-admin-ui
intent: 001-natyarasa-school-platform
phase: inception
status: ready
created: 2026-04-26T15:13:20Z
updated: 2026-04-26T15:13:20Z
unit_type: frontend
default_bolt_type: simple-construction-bolt
---

# Unit Brief: Admin UI

## Purpose

Provide a protected, futuristic, easy-to-use Next.js admin experience for the Natyarasa Director/admin.

## Scope

### In Scope
- Login UI and protected admin shell.
- Dashboard overview with class, student, payment, and program summaries.
- Management screens for classes, students, programs, dance options, and payments.
- Responsive visual design.

### Out of Scope
- Public marketing website pages.
- Gallery pages.
- Student/parent self-service.
- Attendance and curriculum screens.

---

## Assigned Requirements

| FR | Requirement | Priority |
|----|-------------|----------|
| FR-1 | Simple Admin Authentication | Must |
| FR-2 | Admin Dashboard Overview | Must |
| FR-3 | Class List Management | Must |
| FR-4 | Student Records | Must |
| FR-5 | Payment Options and Tracking | Must |
| FR-6 | Program Details Management | Must |
| FR-7 | Dance Options Catalog | Should |
| FR-8 | Registration Baseline | Should |

---

## Domain Concepts

### Key Entities
| Entity | Description | Attributes |
|--------|-------------|------------|
| AdminShell | Protected app frame | nav, session state, responsive layout |
| DashboardCard | Summary widget | title, metric, trend/status |
| ManagementTable | Reusable list/edit surface | rows, filters, actions |

### Key Operations
| Operation | Description | Inputs | Outputs |
|-----------|-------------|--------|---------|
| Render Dashboard | Display summaries | API responses | admin dashboard |
| Manage Records | List/create/edit/archive entities | form data | updated record UI |
| Handle Auth State | Redirect/protect routes | session state | authorized UI |

---

## Story Summary

| Metric | Count |
|--------|-------|
| Total Stories | 4 |
| Must Have | 4 |
| Should Have | 0 |
| Could Have | 0 |

### Stories

| Story ID | Title | Priority | Status |
|----------|-------|----------|--------|
| 001-admin-dashboard-shell | Admin dashboard shell | Must | ready |
| 002-dashboard-summary-cards | Dashboard summary cards | Must | ready |
| 003-management-screens | Management screens | Must | ready |
| 004-responsive-futuristic-design | Responsive futuristic design | Must | ready |

---

## Dependencies

### Depends On
| Unit | Reason |
|------|--------|
| 001-auth-service | Login and route protection |
| 002-school-operations-service | Classes, students, programs, dance options |
| 003-payment-service | Payment options and statuses |

### Depended By
| Unit | Reason |
|------|--------|
| None | User-facing unit |

### External Dependencies
| System | Purpose | Risk |
|--------|---------|------|
| Backend APIs | Admin data | Medium |

---

## Technical Context

### Suggested Technology

Next.js frontend using Bun package management. Use project coding standards for TypeScript strictness, testing, and responsive UI quality.

### Integration Points
| Integration | Type | Protocol |
|-------------|------|----------|
| Auth Service | API | REST |
| School Operations Service | API | REST |
| Payment Service | API | REST |

### Data Storage
| Data | Type | Volume | Retention |
|------|------|--------|-----------|
| UI state/session | Browser/session | Low | Session lifetime |

---

## Constraints

- Must be admin-first and efficient, not marketing-page first.
- Must not have overlapping text or unusable controls across common viewports.
- Futuristic design must not reduce readability.

---

## Success Criteria

### Functional
- [ ] Admin can log in and navigate dashboard screens.
- [ ] Dashboard exposes class, student, payment, and program summaries.
- [ ] Admin can reach core management tasks within 2-3 clicks.

### Non-Functional
- [ ] UI is responsive and visually polished.
- [ ] Critical dashboard interactions have frontend tests.

### Quality
- [ ] All acceptance criteria met.
- [ ] Playwright covers critical admin flow.

---

## Bolt Suggestions

| Bolt | Type | Stories | Objective |
|------|------|---------|-----------|
| 004-admin-ui | Simple | 001-004 | Implement admin UI shell, dashboard, and management screens |
