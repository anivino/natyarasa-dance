---
stage: plan
bolt: 004-admin-ui
created: 2026-04-26T18:26:20Z
---

## Implementation Plan: 004-admin-ui

### Objective

Build a protected, responsive, premium-feeling admin interface for the Natyarasa Director/admin. The UI will provide login, dashboard summaries, and management surfaces for school operations and payment workflows backed by the existing FastAPI APIs.

### Deliverables

1 - **Frontend application scaffold**
   - Add a Next.js TypeScript application structure under `frontend/`.
   - Add package scripts and frontend dependencies needed to build, lint, test, and run the admin UI.

2 - **Authentication experience**
   - Login screen that posts to `/api/auth/login`.
   - Session check against `/api/auth/me`.
   - Protected admin routes that redirect unauthenticated users to login.
   - Logout action that posts to `/api/auth/logout`.

3 - **Admin shell**
   - Responsive navigation for Dashboard, Students, Classes, Programs, Dance Options, and Payments.
   - Work-focused layout optimized for scanning and repeated admin actions.
   - Mobile navigation that remains usable on small screens.

4 - **Dashboard summaries**
   - Summary cards for active students, active classes, active programs, and payment statuses.
   - Empty/loading/error states that keep layout stable.
   - Card actions that navigate to relevant management screens.

5 - **Management screens**
   - Scannable list/create/archive workflows for:
     - students
     - classes
     - programs
     - dance options
     - payment options
     - payment periods
     - student payments
   - User-safe validation and API error display.
   - Reusable table/form patterns where they reduce duplication without hiding feature-specific fields.

6 - **Responsive futuristic design**
   - Dark, high-contrast operational dashboard style with restrained futuristic accents.
   - Dense but readable tables and forms.
   - Stable responsive dimensions so text and controls do not overlap.

7 - **Verification artifacts**
   - Frontend tests for critical interactions where practical.
   - Playwright screenshot/flow verification for login/dashboard/management layout if the environment supports browser installation.
   - `implementation-walkthrough.md` and `test-walkthrough.md` as required by the simple bolt workflow.

### Dependencies

1 - **Auth backend**
   - Required for login, logout, session validation, and protected admin routes.

2 - **School operations backend**
   - Required for students, classes, programs, dance options, and school summary cards.

3 - **Payment backend**
   - Required for payment options, periods, student payments, and payment status summaries.

4 - **Next.js / React / TypeScript**
   - Required to implement the frontend app according to the project technology standard.

5 - **Playwright or frontend test tooling**
   - Required for critical admin flow verification if available after dependency setup.

### Technical Approach

1 - Scaffold `frontend/` as the single Next.js app rather than adding pages at the repo root.
2 - Use App Router with client components for the admin experience.
3 - Use a small typed API client wrapping `fetch` with `credentials: "include"` so session cookies work with the backend.
4 - Keep backend API contracts explicit in frontend TypeScript types.
5 - Implement the first screen as the usable admin dashboard or login gate, not a landing page.
6 - Favor quiet operational UI density over marketing composition: compact summary cards, tables, forms, action bars, and predictable navigation.
7 - Avoid adding a broad design-system dependency unless needed; use local components for tables, buttons, inputs, cards, alerts, and shell navigation.
8 - Use API-backed behavior for management screens, with empty states and validation errors visible without layout jumps.

### Acceptance Criteria

- [ ] Unauthenticated admin page access redirects or gates the user at login.
- [ ] Authenticated admin can open dashboard and see navigation for dashboard, classes, students, payments, and programs.
- [ ] Navigation opens the correct admin screen.
- [ ] Dashboard displays active student, class, payment, and program summaries.
- [ ] Dashboard handles empty, loading, and error states cleanly.
- [ ] Summary cards navigate to related management screens.
- [ ] Management screens display existing records in scannable lists.
- [ ] Create/edit/archive actions update the UI after successful saves.
- [ ] Validation and API failures show user-safe messages.
- [ ] Desktop, tablet, and mobile layouts avoid overlapping text or unusable controls.
- [ ] Critical dashboard/admin interactions are covered by tests or documented verification.

### Risks and Mitigations

1 - **No existing frontend scaffold**
   - Mitigation: Keep the initial scaffold small, conventional, and isolated under `frontend/`.

2 - **Dependency installation may require network approval**
   - Mitigation: Add dependencies explicitly and request approval if package installation is blocked by the sandbox.

3 - **Backend and frontend dev servers may need coordination**
   - Mitigation: Document required URLs and use a configurable API base URL.

4 - **Dense management screens can become cramped on mobile**
   - Mitigation: Use responsive table-to-card behavior and fixed control sizing to preserve usability.
