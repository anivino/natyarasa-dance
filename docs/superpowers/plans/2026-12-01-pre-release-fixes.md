# Pre-release Fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make natyarasa.co.uk safe to open to students and parents: close the portal takeover, actually deliver messages, back up the data, and fix the remaining audit findings.

**Architecture:** Fixes stay inside the existing FastAPI domains and the Next.js admin/student pages. One new long-running process (`worker`: sends queued emails, applies the retention rule) and one backup container are added to `docker-compose.yml`. No new Python dependencies (email uses the standard library's `smtplib`).

**Tech Stack:** FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Next.js (App Router), Docker Compose, Cloudflare Tunnel.

**Spec:** the pre-release audit of 1 Dec 2026 (summarised in the PR description) plus these decisions from Vino:
- WhatsApp copies are sent by hand through one-click links in the admin outbox; email is sent automatically.
- Siblings who share a parent's email each get their own login (own invite, own password); if one password matches several children, the parent picks the child after signing in.
- Deliver as a PR on `vinovee/natyarasa-dance`.
- A website chatbot (AI, public information only) follows in a separate plan after this one.

## Global Constraints

- Never commit real env files (`.env`, `.env.public`); only `*.example` templates with placeholders.
- No new Python packages; npm changes are upgrades of existing packages only.
- Payment records are never deleted (kept for tax); erasure anonymises the student instead.
- Phone numbers without a country code are treated as UK numbers.
- Each task ends with all backend (`pytest`) and frontend (`npm test`) tests passing and one commit.

## Review Focus

- SMTP server down or wrong password: queued emails must stay queued (not lost, not marked sent) and be retried next round. Test in Task 6.
- A parent reuses one password for two children: sign-in must ask which child, never silently pick one. Test in Task 3.
- Login limiter behind Cloudflare: when the `CF-Connecting-IP` header is missing, the per-IP limit must not apply (all traffic would share the frontend container's IP and lock everyone out). Test in Task 4.
- `pg_dump` fails (wrong password, disk full): no file that looks like a valid backup may be left behind. Checked in Task 5.
- A reminder scheduled for 18:00 in British Summer Time must be stored as 17:00 UTC, not 18:00 UTC. Handled in Task 6 by sending ISO timestamps with an offset.

---

### Task 1: Remove student self-registration

Anyone who knows an enrolled student's email can currently register as them and take over the account; the endpoint also reveals who is enrolled. Invites become the only way in. The frontend has no registration form, so this is backend-only.

**Files:**
- Modify: `backend/app/domains/student_portal/routes.py` (delete `register`)
- Modify: `backend/app/domains/student_portal/service.py` (delete `StudentPortalService.register`)
- Modify: `backend/app/domains/student_portal/schemas.py` (delete `StudentPortalRegisterRequest`)
- Test: `backend/tests/domains/school_operations/test_school_operations_routes.py`

**Interfaces:**
- Produces: test helper `claim_portal(client, student_id: str, password: str) -> None` (issues an invite as the signed-in admin, then claims it) in the test module, for later tasks.

- [ ] **Step 1:** Replace `test_student_portal_registration_rejects_unknown_students` with `test_student_self_registration_is_not_available`: `POST /api/student/register` with an enrolled student's email returns 404 and `GET /api/student/me` afterwards returns 401.
- [ ] **Step 2:** Run it; expect FAIL (endpoint still returns 200).
- [ ] **Step 3:** Delete the route, service method and schema; switch the attendance test from `register` to `claim_portal`.
- [ ] **Step 4:** `pytest -q`; expect all pass.
- [ ] **Step 5:** Commit `Remove student self-registration`.

### Task 2: Make portal invite links work and visible

The emailed link points to `/student/claim`, which does not exist (404). The page that claims invites is `/student?token=…`.

**Files:**
- Modify: `backend/app/domains/school_operations/service.py` (`create_student_portal_invite`)
- Modify: `frontend/app/admin/page.tsx` (`StudentsScreen.issuePortalInvite`)
- Test: `backend/tests/domains/school_operations/test_school_operations_routes.py`

- [ ] **Step 1:** In `test_admin_invite_allows_student_to_claim_portal_login` assert `urlparse(invite_url).path == "/student"`.
- [ ] **Step 2:** Run; expect FAIL (`/student/claim`).
- [ ] **Step 3:** Build the URL as `{base_url}/student?token=…`. In the admin page, copy `invite_url` to the clipboard (`navigator.clipboard.writeText`, failure ignored) and show it in the message: `Portal invite created. Link (copied): <url>`.
- [ ] **Step 4:** `pytest -q` and `npm test`; expect pass.
- [ ] **Step 5:** Commit `Fix portal invite links and show them to the admin`.

### Task 3: Sign-in for siblings who share an email

`login` takes the first student with the email, so a second child can never sign in, and profile updates refuse an email another child already uses.

**Files:**
- Modify: `backend/app/domains/student_portal/schemas.py`, `service.py`, `routes.py`
- Modify: `frontend/lib/api.ts` (`request`), `frontend/app/student/page.tsx`
- Test: `backend/tests/domains/school_operations/test_school_operations_routes.py`

**Interfaces:**
- Produces: `StudentPortalLoginRequest.student_id: str | None = None`; `StudentPortalService.login(email: str, password: str, student_id: str | None = None) -> tuple[Student, str, datetime]`; on several matches it raises `StudentChoiceRequired(StudentPortalError)` (status 409) whose `students` is `list[{"id": str, "name": str}]`, returned to the client as `detail.error.students`.
- Produces (frontend): errors thrown by `request()` carry `students?: {id: string; name: string}[]`.

- [ ] **Step 1:** Write `test_siblings_sharing_an_email_can_each_sign_in`. Two students share `family@example.com`; claim them with different passwords; each password signs into its own child (`me.first_name`). Then set both to the same password: login returns 409 with two `students`, and login with `student_id` returns 200 for that child. A wrong password returns 401. Also, `PATCH /api/student/me` setting the shared email on a third student returns 200.
- [ ] **Step 2:** Run; expect FAIL.
- [ ] **Step 3:** In the service, collect active, portal-enabled students with the email whose password verifies (filtered by `student_id` when given). Zero matches raise `InvalidCredentialsError`, one match signs in, several raise `StudentChoiceRequired`. Remove the email-uniqueness check in `update_profile`. Pass `students` through `portal_http_exception`.
- [ ] **Step 4:** On the student page, when sign-in fails with `students`, keep the submitted email and password in memory and show one button per child ("Sign in as Leela"); clicking re-posts with `student_id`.
- [ ] **Step 5:** `pytest -q`, `npm test`; expect pass. Commit `Let siblings who share an email sign in separately`.

### Task 4: Limit failed sign-in attempts

**Files:**
- Create: `backend/app/core/rate_limit.py`
- Modify: `backend/app/domains/auth/routes.py` (`login`), `backend/app/domains/student_portal/routes.py` (`login`)
- Create: `backend/tests/conftest.py` (autouse fixture clearing limiter state)
- Test: `backend/tests/core/test_rate_limit.py`

**Interfaces:**
- Produces: `class FailureLimiter(limit: int, window_seconds: int, clock: Callable[[], float] = time.monotonic)` with `retry_after(key: str) -> int` (0 = allowed), `fail(key: str) -> None`, `clear(key: str) -> None`, `reset() -> None`. Module helpers: `check_login_allowed(request: Request, email: str) -> None` (raises `HTTPException(429, headers={"Retry-After": …})`), `record_login_failure(request: Request, email: str) -> None`, `record_login_success(email: str) -> None`, `reset_login_limits() -> None`.
- Values: 5 failures per email per 15 minutes; 30 failures per client IP per 15 minutes. The IP comes from `CF-Connecting-IP` only, and the IP limit is skipped when that header is absent.

- [ ] **Step 1:** Unit tests with a fake clock: the 6th check within the window is blocked, it's allowed again after the window, and `clear` resets the key. Route tests: after 5 wrong admin passwords, the correct password gets 429 with `Retry-After`. After 30 failures spread over different emails from the same `CF-Connecting-IP`, the next login gets 429. Without the header, 30 failures over different emails do not block a 31st email.
- [ ] **Step 2:** Run; expect FAIL (module missing).
- [ ] **Step 3:** Implement with an in-memory dict of failure timestamps. Add a `shortcut:` comment (per-process and reset on restart; move to the database if the backend ever runs more than one worker process). Check before verifying the password so blocked attempts cost no hashing.
- [ ] **Step 4:** `pytest -q`; expect pass. Commit `Rate-limit failed sign-ins`.

### Task 5: Nightly database backups

**Files:**
- Create: `deploy/backup/backup-loop.sh`
- Modify: `docker-compose.yml` (new `backup` service), `.gitignore` and `.dockerignore` (`backups/`), `.env.public.example` (`BACKUP_DIR`, `BACKUP_KEEP_DAYS`), `README.md` (backup, restore, moving to the Mac mini)

**Interfaces:**
- `backup-loop.sh [dir]` (default `/backups`): dumps with `pg_dump -Fc` (connection from `PG*` env vars) to `natyarasa-YYYYmmdd-HHMMSS.dump` via a `.partial` file renamed on success, deletes dumps older than `BACKUP_KEEP_DAYS` (default 30), then sleeps 24 h. It runs once at start-up, so `docker compose restart backup` takes a backup now.
- Compose service `backup`: `postgres:16-alpine`, no profile (always runs), mounts `${BACKUP_DIR:-./backups}:/backups`.

- [ ] **Step 1:** Against a throwaway local Postgres 16 holding a migrated database with one student, run the script with `timeout` and a temp dir: one `.dump` appears and no `.partial`. With a wrong `PGPASSWORD`: no `.dump`, no `.partial`, and an error on stderr.
- [ ] **Step 2:** Restore that dump into an empty database with the README command (`pg_restore --clean --if-exists --no-owner`); the student row is present.
- [ ] **Step 3:** `docker compose --env-file .env.public.example config` validates.
- [ ] **Step 4:** Commit `Back up the database nightly`.

### Task 6: Deliver announcements, reminders and invites

**Files:**
- Modify: `backend/app/core/config.py` (`smtp_host: str | None = None`, `smtp_port: int = 587`, `smtp_username`, `smtp_password`, `smtp_from: str | None = None`)
- Create: `backend/app/domains/school_operations/delivery.py`
- Create: `backend/app/worker.py`
- Modify: `backend/app/domains/school_operations/schemas.py`, `service.py`, `routes.py`
- Modify: `docker-compose.yml` (new `worker` service; SMTP env vars passed to `backend` and `worker`), `.env.public.example`, `README.md` (email setup: Cloudflare Email Service SMTP or any SMTP provider)
- Create: `frontend/lib/notifications.ts`; Modify: `frontend/app/admin/page.tsx`
- Test: `backend/tests/domains/school_operations/test_delivery.py`, `frontend/test/notifications.test.ts`

**Interfaces:**
- Produces: `send_due_emails(session: Session, sender_from: str, send: Callable[[EmailMessage], None], now: datetime) -> int`. It sends email reminders with status `ready_to_send` whose `scheduled_for` is empty or due, at most 50 per run, and sets `sent` plus `sent_at` after each one. A recipient refused by the server (`SMTPRecipientsRefused`) sets `failed` and continues. Any other error stops the run and leaves the remaining reminders queued.
- Produces: `smtp_send(settings: Settings) -> Callable[[EmailMessage], None]` (STARTTLS, login when a username is set).
- Produces: `PATCH /api/admin/school/reminders/{id}` with `{"status": "sent" | "cancelled"}`; `sent` also sets `sent_at`.
- Produces: `CommunicationReminderCreatedResponse.email_delivery_enabled: bool` (true when `smtp_host` is set).
- Produces (frontend): `whatsAppNumber(raw: string) -> string` (`07700 900000` → `447700900000`, `+44 7700…` → `447700…`, `0044…` → `44…`) and `reminderStatusLabel(status: string) -> string` (`ready_to_send` → "Waiting to send", `sent` → "Sent", `failed` → "Failed", `cancelled` → "Cancelled", `pending_provider` → "Not sent (manual)").
- `worker.py main()`: every 60 s runs `send_due_emails` when SMTP is set up; once every 24 h runs `purge_stale_enquiries` (Task 7).

- [ ] **Step 1:** Backend tests with a fake `send`: a due email is sent and marked; one scheduled for the future is untouched; WhatsApp rows are untouched; a `ConnectionError` leaves rows `ready_to_send`; a refused recipient becomes `failed`. Route test for the PATCH. Frontend tests for `whatsAppNumber`.
- [ ] **Step 2:** Run; expect FAIL.
- [ ] **Step 3:** Implement. Admin page: the outbox shows `reminderStatusLabel`, a "Mark sent" action on `ready_to_send` rows, and WhatsApp links built with `whatsAppNumber`. Creation messages say emails go out automatically within a minute (or that email isn't set up and to use the Open links), and that WhatsApp messages are opened and sent from the outbox. `scheduled_for` is sent as `new Date(value).toISOString()`.
- [ ] **Step 4:** `pytest -q`, `npm test`; expect pass. Commit `Send queued emails and make the outbox honest`.

Out of scope: consent-form and enquiry follow-up notes (`pending_provider`) are not sent automatically. They need a consent-form feature of their own.

### Task 7: Apply the retention promise and support erasure

The privacy page promises that enquiries that did not lead to enrolment are deleted 12 months after the last contact. Nothing does that today, and records can only be archived.

**Files:**
- Create: `backend/app/domains/school_operations/retention.py`
- Modify: `backend/app/worker.py` (daily purge), `README.md` ("Handling a deletion request")
- Test: `backend/tests/domains/school_operations/test_retention.py`

**Interfaces:**
- Produces: `ENQUIRY_RETENTION_DAYS = 365` (comment: keep in step with `enquiryRetentionMonths` in `frontend/lib/site-content.ts`); `purge_stale_enquiries(session: Session, now: datetime) -> int` deletes enquiries whose status is not `joined` and whose `updated_at` is older than the retention period, along with their reminders. `erase_student(session: Session, student_id: str) -> None` sets the name to "Erased" and clears the other name, contact, guardian, notes and password fields, disables the portal and archives the student. It deletes the student's sessions, invites, reminders, consent forms and registration records, and keeps payments and attendance. `erase_enquiry(session: Session, enquiry_id: str) -> None`. CLI: `python -m backend.app.domains.school_operations.retention erase-student <id> | erase-enquiry <id>`.

- [ ] **Step 1:** Tests: an old `contacted` enquiry and its reminder are deleted; an old `joined` one and a recent one are kept. `erase_student` clears the personal fields and the student's payment row still exists.
- [ ] **Step 2:** Run; expect FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** `pytest -q`; expect pass. Commit `Delete stale enquiries and add an erasure command`.

### Task 8: Payment change history

**Files:**
- Modify: `backend/app/domains/payments/models.py` (new `StudentPaymentChange`), `service.py`, `routes.py`, `schemas.py`, `repository.py`
- Create: `backend/alembic/versions/20261201_2200_create_student_payment_changes.py` (down_revision `20260428_1100`)
- Modify: `frontend/lib/api.ts`, `frontend/app/admin/page.tsx` (`StudentPaymentsScreen`)
- Test: `backend/tests/domains/payments/test_payment_routes.py`

**Interfaces:**
- Produces: table `student_payment_changes`: `id`, `student_payment_id` (FK, indexed), `admin_user_id` (FK `admin_users.id`, `ondelete=SET NULL`, nullable), `changes` (JSON `{field: [old, new]}`, values as strings or null), `created_at`. `StudentPayment.changes` is ordered newest first. `PaymentService.upsert_student_payment(payload, admin_user_id: str)` and `update_student_payment(id, payload, admin_user_id: str)` record a change only when a field actually changed. `StudentPaymentResponse.changes: list[{changes, changed_by: str | None, created_at}]`.

- [ ] **Step 1:** Test: create a payment, then mark it paid with `amount_paid` 45. The list shows two changes, newest first, `changed_by == "Natyarasa Admin"`, and `changes["status"] == ["pending", "paid"]`. A no-op update adds no change.
- [ ] **Step 2:** Run; expect FAIL.
- [ ] **Step 3:** Implement the model, migration, service diff and selectinload. In the admin UI, each row's action cell gets a `<details>` element listing "date, who: field old → new".
- [ ] **Step 4:** `pytest -q`, `npm test`. Run `alembic upgrade head`, then `downgrade -1`, then `upgrade head` on a throwaway Postgres 16; all succeed. Commit `Record who changed each payment`.

### Task 9: Supported frontend platform

Next.js 14 and Node 20 no longer get security fixes, and `npm audit` reports 1 critical and 2 high advisories.

**Files:**
- Modify: `frontend/package.json` (latest Next.js 16, React 19, matching `@types/*` and `eslint-config-next`, `sharp` ≥ 0.35.6), new `frontend/package-lock.json`
- Modify: `frontend/app/api/[...path]/route.ts` (`params` is now a Promise: `const { path } = await context.params`)
- Modify: `frontend/Dockerfile` (`node:24-slim`, copy the lockfile, `npm ci`), plus lint config if `next lint` is gone
- Fallback if Next 16 breaks the build in a way that can't be fixed quickly: latest Next 15.5.x instead (≥ 15.5.29).

- [ ] **Step 1:** Upgrade, then run `npm test` and `npm run build`; both pass.
- [ ] **Step 2:** `npm audit --omit=dev` reports 0 critical/high (any residue is listed in the PR with why it doesn't apply).
- [ ] **Step 3:** Start the built site with the backend locally. `/`, `/student`, `/login`, `/admin` and `/privacy` return 200. `POST /api/auth/login` through the proxy sets the cookie, and `/api/auth/me` works with it.
- [ ] **Step 4:** Commit `Upgrade to a supported Next.js, React and Node`.

### Task 10: Run the tests on every change

**Files:**
- Create: `.github/workflows/tests.yml`

- On `push` to `main` and on every `pull_request`. The backend job uses Python 3.12 and a `postgres:16` service: `pip install -r requirements-dev.txt`, `pytest -q`, then `alembic upgrade head` against the service. The frontend job uses Node 24: `npm ci`, `npm test`, `npm run build`.

- [ ] **Step 1:** Run the same commands locally; all pass.
- [ ] **Step 2:** Commit `Run tests in CI`. After pushing, the PR shows both jobs green.

### Finish

- [ ] The whole branch passes: backend tests, frontend tests and build, migrations from empty on Postgres 16, and a backup/restore round trip.
- [ ] Push `fix/pre-release-hardening` and open the PR, listing the setup Vino has to do (SMTP settings, `BACKUP_DIR`, rebuild).
- [ ] Next: a separate plan for the public-information chatbot.
