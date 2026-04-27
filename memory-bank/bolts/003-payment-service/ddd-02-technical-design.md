---
stage: design
bolt: 003-payment-service
created: 2026-04-26T18:11:31Z
---

## Technical Design: 003-payment-service

### Architecture Pattern

Use the existing FastAPI domain/service/repository pattern with SQLAlchemy persistence and Alembic migrations. The payment domain will be implemented as a backend feature module with explicit Pydantic API schemas, service-layer validation, SQLAlchemy repositories, and protected admin routes.

Rationale:

1 - The project standards define FastAPI, SQLAlchemy, Alembic, and feature-oriented backend domains.
2 - Payment tracking is manual and school-scale for MVP, so a simple transactional CRUD/service design is sufficient.
3 - Student payments depend on stable student references from school operations, so relational foreign keys are appropriate.
4 - Prior ADRs require protected backend APIs and preserving historical references to archived school records.

### Layer Structure

```text
┌─────────────────────────────────────┐
│ Presentation                         │ FastAPI routes, request/response schemas, auth dependency
├─────────────────────────────────────┤
│ Application                          │ Payment option, period, tracking, and summary services
├─────────────────────────────────────┤
│ Domain                               │ Payment status, period type, archive rules, duplicate rules
├─────────────────────────────────────┤
│ Infrastructure                       │ SQLAlchemy models, repositories, Alembic migration
└─────────────────────────────────────┘
```

Layer responsibilities:

1 - **Presentation**
   - Expose protected REST endpoints under `/admin/payments`.
   - Validate request shapes with Pydantic.
   - Normalize domain errors into structured API errors.
   - Require the existing admin session dependency on every route.

2 - **Application**
   - Enforce payment option, period, and student payment workflows.
   - Validate student references against school operations data.
   - Upsert current student-period payment status.
   - Compute paid, pending, and overdue summary counts.

3 - **Domain**
   - Define valid statuses: `paid`, `pending`, `overdue`.
   - Define valid period types: `month`, `term`, `custom`.
   - Define archive semantics for payment options and periods.
   - Define duplicate handling for one current payment per student and period.

4 - **Infrastructure**
   - Persist payment data in PostgreSQL through SQLAlchemy.
   - Reference `students.id` from the school operations tables.
   - Add indexes for student-period lookup and status summary queries.

### API Design

All endpoints are under `/admin/payments`. All endpoints require a valid admin session cookie through the auth service dependency.

1 - **Payment Options**
   - `GET /admin/payments/options`
     - Query: `active_only: bool = true`
     - Response: `PaymentOptionListResponse`
   - `POST /admin/payments/options`
     - Request: `PaymentOptionCreateRequest`
     - Response: `PaymentOptionResponse`
   - `PATCH /admin/payments/options/{payment_option_id}`
     - Request: `PaymentOptionUpdateRequest`
     - Response: `PaymentOptionResponse`
   - `POST /admin/payments/options/{payment_option_id}/archive`
     - Request: none
     - Response: `PaymentOptionResponse`

2 - **Payment Periods**
   - `GET /admin/payments/periods`
     - Query: `active_only: bool = true`
     - Response: `PaymentPeriodListResponse`
   - `POST /admin/payments/periods`
     - Request: `PaymentPeriodCreateRequest`
     - Response: `PaymentPeriodResponse`
   - `PATCH /admin/payments/periods/{payment_period_id}`
     - Request: `PaymentPeriodUpdateRequest`
     - Response: `PaymentPeriodResponse`
   - `POST /admin/payments/periods/{payment_period_id}/archive`
     - Request: none
     - Response: `PaymentPeriodResponse`

3 - **Student Payments**
   - `GET /admin/payments/student-payments`
     - Query: `student_id: optional`, `payment_period_id: optional`
     - Response: `StudentPaymentListResponse`
   - `POST /admin/payments/student-payments`
     - Request: `StudentPaymentUpsertRequest`
     - Response: `StudentPaymentResponse`
     - Behavior: creates or updates the current payment for the student and period.
   - `PATCH /admin/payments/student-payments/{student_payment_id}`
     - Request: `StudentPaymentUpdateRequest`
     - Response: `StudentPaymentResponse`

4 - **Summary**
   - `GET /admin/payments/summary`
     - Query: `payment_period_id: optional`
     - Response: `PaymentSummaryResponse`
     - Fields: `paid_count`, `pending_count`, `overdue_count`, `total_count`

### API Schemas

1 - **PaymentOptionCreateRequest**
   - Fields: `name`, `description`
   - Validation: `name` is required and non-empty.

2 - **PaymentOptionUpdateRequest**
   - Fields: `name`, `description`
   - Validation: `name` cannot be blank when provided.

3 - **PaymentPeriodCreateRequest**
   - Fields: `label`, `period_type`, `start_date`, `end_date`
   - Validation: `label` is required; `period_type` is one of `month`, `term`, `custom`; `end_date` cannot be before `start_date`.

4 - **PaymentPeriodUpdateRequest**
   - Fields: `label`, `period_type`, `start_date`, `end_date`
   - Validation: same field-level rules as create when fields are present.

5 - **StudentPaymentUpsertRequest**
   - Fields: `student_id`, `payment_period_id`, `payment_option_id`, `amount_due`, `amount_paid`, `currency`, `status`, `paid_on`, `due_date`, `notes`
   - Validation:
     - `student_id` and `payment_period_id` are required.
     - `status` is one of `paid`, `pending`, `overdue`.
     - Amount fields cannot be negative.
     - `currency` defaults to `GBP` for MVP if omitted.
     - `payment_option_id` is optional.

6 - **StudentPaymentUpdateRequest**
   - Fields: `payment_option_id`, `amount_due`, `amount_paid`, `currency`, `status`, `paid_on`, `due_date`, `notes`
   - Validation: same payment field rules as upsert when fields are present.

7 - **Response Fields**
   - Payment option and period responses include `id`, display fields, `status`, `created_at`, `updated_at`, and `archived_at`.
   - Student payment responses include `student_id`, `payment_period_id`, optional `payment_option_id`, amount fields, `currency`, payment `status`, dates, notes, and linked option/period summaries.

### Data Persistence

Use PostgreSQL tables created through Alembic. Use string UUID primary keys for consistency with existing backend domains.

1 - **payment_options**
   - Columns: `id`, `name`, `description`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: one-to-many optional reference from `student_payments`.
   - Indexes: `status`, `name`.

2 - **payment_periods**
   - Columns: `id`, `label`, `period_type`, `start_date`, `end_date`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: one-to-many with `student_payments`.
   - Indexes: `status`, `period_type`, `start_date`, `end_date`.

3 - **student_payments**
   - Columns: `id`, `student_id`, `payment_period_id`, `payment_option_id`, `amount_due`, `amount_paid`, `currency`, `status`, `paid_on`, `due_date`, `notes`, `created_at`, `updated_at`
   - Relationships:
     - many-to-one to `students`
     - many-to-one to `payment_periods`
     - optional many-to-one to `payment_options`
   - Indexes:
     - unique `student_id`, `payment_period_id`
     - `student_id`
     - `payment_period_id`
     - `status`
     - `payment_option_id`

### Archive Design

1 - Use `status = archived` and `archived_at` for payment options and payment periods.
2 - Do not physically delete payment options, payment periods, or student payment records through MVP APIs.
3 - Default option and period lists filter to `status = active`.
4 - Existing student payment records remain readable when an option, period, or student is archived.
5 - New student payment records should use active students and active periods. Payment options are optional, but if provided for new records they should be active.

### Student Reference Design

1 - `student_payments.student_id` references `students.id` from the school operations domain.
2 - Student lookup validates that the student exists before creating or updating a student payment.
3 - Archived students remain readable through historical payment records.
4 - For new payment records, archived students are rejected unless a future explicit historical-entry workflow is designed.
5 - Student details are not duplicated into payment records for MVP; admin UI can join or fetch student details separately.

### Duplicate Handling

1 - MVP stores one current payment record per `student_id` and `payment_period_id`.
2 - `POST /admin/payments/student-payments` acts as an upsert:
   - no existing record: create it
   - existing record: update latest status and payment fields
3 - This matches the story requirement that updating paid, pending, or overdue shows the latest status.
4 - Full audit history of payment status changes is out of MVP scope.

### Security Design

1 - **Authentication**
   - All `/admin/payments/*` endpoints require the auth service session validation dependency.
   - Session storage follows ADR-002.

2 - **Authorization**
   - MVP has one admin capability level.
   - No student, parent, or public payment routes are exposed.

3 - **Data Protection**
   - Do not log session tokens, credentials, or free-text payment notes.
   - Return structured user-safe errors.
   - Do not include online payment provider fields because provider integration is out of scope.

### NFR Implementation

1 - **Performance**
   - Use indexed `status` and `payment_period_id` columns for dashboard summaries.
   - Use aggregate count queries grouped by status instead of loading records.
   - Use unique student-period lookup for efficient upsert behavior.

2 - **Reliability**
   - Use transactions for upsert operations.
   - Validate references before persistence.
   - Archive operations should be idempotent where practical.

3 - **Scalability**
   - Repository methods isolate summary query behavior for later optimization.
   - School-scale data does not require read models or caching for MVP.

4 - **Maintainability**
   - Keep request and response schemas explicit.
   - Keep domain errors separate from HTTP exceptions.
   - Keep payment domain code separate from school operations while referencing student records relationally.

### Error Handling

1 - **Validation Failure**
   - HTTP status: `422 Unprocessable Entity`
   - Code: `PAYMENT_VALIDATION_ERROR`
   - Response: user-safe validation message.

2 - **Missing Record**
   - HTTP status: `404 Not Found`
   - Code: `PAYMENT_RECORD_NOT_FOUND`
   - Response: requested payment record, option, period, or student was not found.

3 - **Archived Reference**
   - HTTP status: `409 Conflict`
   - Code: `PAYMENT_ARCHIVED_REFERENCE`
   - Response: new payment records must use active students, periods, and options when provided.

4 - **Invalid Status**
   - HTTP status: `422 Unprocessable Entity`
   - Code: `PAYMENT_INVALID_STATUS`
   - Response: payment status must be paid, pending, or overdue.

5 - **Unauthenticated**
   - HTTP status: `401 Unauthorized`
   - Code: inherited from auth protected-session design.
   - Response: user-safe auth failure.

### External Dependencies

1 - **Auth Service**
   - Purpose: validate admin session before payment APIs run.
   - Integration: FastAPI dependency using existing session validation.

2 - **School Operations Service**
   - Purpose: provide stable student records for payment tracking.
   - Integration: relational reference to `students.id` and repository validation of student existence/status.

3 - **PostgreSQL**
   - Purpose: system of record for payment options, periods, and student payment statuses.
   - Integration: SQLAlchemy repositories and Alembic migrations.

4 - **Admin UI**
   - Purpose: consume protected payment APIs for management screens and dashboard cards.
   - Integration: Next.js calls FastAPI endpoints with admin session cookie.

### Implementation Plan

1 - Add `payment` backend domain module with models, schemas, repositories, services, routes, and errors.
2 - Add Alembic migration for payment tables and indexes.
3 - Wire payment routes into the FastAPI application under `/api/admin/payments`.
4 - Reuse auth protected-session dependency for every payment route.
5 - Reference school operations `Student` records for validation and relational integrity.
6 - Add route/service tests for option management, period validation, student payment upsert, archived-reference rejection, and summary counts.

### Story Coverage

1 - **001-manage-payment-options**
   - Covered by payment option endpoints, `payment_options` table, archive behavior, and active-only option listing.

2 - **002-track-student-payments**
   - Covered by payment period endpoints, student payment upsert/update endpoints, `student_payments` table, student reference validation, and status validation.

3 - **003-payment-status-summary**
   - Covered by summary endpoint, indexed status/period fields, and grouped count query design.
