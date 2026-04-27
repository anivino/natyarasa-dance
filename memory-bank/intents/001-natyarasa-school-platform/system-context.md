---
intent: 001-natyarasa-school-platform
phase: inception
status: context-defined
updated: 2026-04-26T15:13:20Z
---

# Natyarasa School Platform - System Context

## System Overview

The Natyarasa School Platform is an admin-first web application for managing core dance school operations. The Director/admin uses a protected dashboard to view classes, students, payment statuses, programs, and dance options.

## Actors

- **Natyarasa Director/admin** (Human): Primary MVP user. Manages students, classes, programs, dance options, and payment tracking.
- **Prospective/current student or parent** (Human, future): Source of registration information, but public self-service is out of MVP scope.
- **Authentication provider/session system** (System): Protects admin access. Exact implementation is TBD during construction design.
- **Payment provider** (External system, future): Online checkout is out of MVP scope; MVP stores manual payment options and tracking.

## Context Diagram

```mermaid
C4Context
    title System Context - Natyarasa School Platform

    Person(admin, "Natyarasa Director/admin", "Primary MVP user")
    Person(student, "Student/Parent", "Future or manually entered registration source")
    System(platform, "Natyarasa School Platform", "Admin dashboard and school operations system")
    SystemDb(db, "PostgreSQL", "Stores students, classes, programs, dance options, payment records, and auth data")
    System_Ext(auth, "Auth/session mechanism", "Simple admin authentication")
    System_Ext(payment, "Payment provider", "Future online payment integration")

    Rel(admin, platform, "Uses protected admin UI")
    Rel(student, admin, "Provides registration/payment information outside system")
    Rel(platform, db, "Reads/writes operational data")
    Rel(platform, auth, "Validates admin session")
    Rel(platform, payment, "Future integration")
```

## External Integrations

- **Authentication/session mechanism**: Required for MVP; implementation decision deferred to construction design.
- **Payment provider**: Not required for MVP. Manual payment options and tracking are in scope.

## Data Flows

### Inbound

- Admin login credentials/session requests.
- Admin-created student, class, program, dance option, and payment records.
- Manual payment status updates by student and month/term.

### Outbound

- Dashboard summaries for student counts, class counts/list, payment statuses, and program summaries.
- Management list/detail responses for admin pages.
- User-safe validation and authentication error responses.

## High-Level Constraints

- Admin-only MVP; no public self-service account workflows.
- PostgreSQL is the system of record.
- FastAPI owns backend persistence and API access.
- Next.js owns the admin UI.
- Online checkout, attendance, curriculum progress, galleries, and public website pages are deferred.

## Key NFR Goals

- Protected admin routes.
- Dashboard p95 API response under 500ms for MVP-scale data.
- Futuristic but usable visual design.
- Core admin tasks reachable within 2-3 clicks.
- No overlapping UI across desktop, tablet, or mobile widths.
