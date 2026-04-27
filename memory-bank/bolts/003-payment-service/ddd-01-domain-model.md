---
stage: model
bolt: 003-payment-service
created: 2026-04-26T18:08:40Z
---

## Static Model: 003-payment-service

### Bounded Context

The payment service context owns manual payment tracking for Natyarasa Dance. It manages payment options, payment periods, student payment records, and paid/pending/overdue summaries for admin review. It depends on the auth context for protected admin access and on the school operations context for stable student references. It does not own online checkout, payment provider integrations, invoices, receipts, automated billing, or revenue forecasting.

### Entities

1 - **PaymentOption**: Admin-managed payment method or plan used when tracking student payments.
   - Properties: `id`, `name`, `description`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Name is required.
     - Active payment options are available when recording payment status.
     - Archived payment options are excluded from active option lists by default.
     - Archived payment options remain readable through historical payment records.

2 - **PaymentPeriod**: Month or term for which payment status is tracked.
   - Properties: `id`, `label`, `period_type`, `start_date`, `end_date`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Label is required.
     - Period type must identify whether the period is monthly, term-based, or another school-defined period.
     - Start and end dates are optional for MVP labels but must be valid when provided.
     - Archived periods remain visible through existing payment records.

3 - **StudentPayment**: Manual payment status record for one student in one payment period.
   - Properties: `id`, `student_id`, `payment_period_id`, `payment_option_id`, `amount_due`, `amount_paid`, `status`, `paid_on`, `due_date`, `notes`, `created_at`, `updated_at`
   - Business rules:
     - Student reference is required and must point to a known student from school operations.
     - Payment period reference is required.
     - Payment status must be one of paid, pending, or overdue.
     - A student can have at most one active payment record for a payment period in MVP.
     - Updating status replaces the latest status shown for that student and period.
     - Historical records remain readable if the student, period, or payment option is archived.
     - New records should use active students, active periods, and active payment options unless intentionally recording historical data.

### Value Objects

1 - **PaymentStatus**
   - Properties: `value`
   - Allowed values: `paid`, `pending`, `overdue`
   - Constraints:
     - Required for every student payment record.
     - Summary counts group by this value.

2 - **PaymentOptionStatus**
   - Properties: `value`
   - Allowed values: `active`, `archived`
   - Constraints:
     - Archived options are excluded from active option lists by default.
     - Archived options can remain referenced historically.

3 - **PaymentPeriodStatus**
   - Properties: `value`
   - Allowed values: `active`, `archived`
   - Constraints:
     - Archived periods are excluded from active period lists by default.
     - Archived periods can remain referenced historically.

4 - **PaymentPeriodType**
   - Properties: `value`
   - Allowed values: `month`, `term`, `custom`
   - Constraints:
     - Supports both monthly and term labels for MVP.
     - `custom` allows school-defined labels without forcing premature calendar rules.

5 - **MoneyAmount**
   - Properties: `amount`, `currency`
   - Constraints:
     - Amount is optional for MVP status tracking.
     - Amount cannot be negative when provided.
     - Currency defaults to the school operating currency if not provided during design.

6 - **PaymentDateRange**
   - Properties: `start_date`, `end_date`
   - Constraints:
     - Both dates are optional for MVP.
     - End date must not be earlier than start date when both are present.

7 - **StudentReference**
   - Properties: `student_id`
   - Constraints:
     - Must reference a student record owned by school operations.
     - Payment records preserve the reference even if the student is later archived.

### Aggregates

1 - **PaymentOption Aggregate**
   - Root: `PaymentOption`
   - Members: none
   - Invariants:
     - Payment option name is required.
     - Archive does not modify existing student payment records.
     - Active option lists exclude archived options unless explicitly requested.

2 - **PaymentPeriod Aggregate**
   - Root: `PaymentPeriod`
   - Members: `PaymentDateRange`
   - Invariants:
     - Payment period label is required.
     - Period type is required.
     - Archive does not modify existing student payment records.

3 - **StudentPayment Aggregate**
   - Root: `StudentPayment`
   - Members: `StudentReference`, `PaymentStatus`, optional `PaymentOption`, required `PaymentPeriod`, optional `MoneyAmount`
   - Invariants:
     - Student and period references are required.
     - Status is required and limited to paid, pending, or overdue.
     - There is only one current payment status per student and period for MVP.
     - Payment option is optional so a status can be tracked even when the method or plan is unknown.

### Domain Events

1 - **PaymentOptionCreated**
   - Trigger: Admin creates a valid payment option.
   - Payload: `payment_option_id`, `name`, `occurred_at`, `admin_user_id`

2 - **PaymentOptionArchived**
   - Trigger: Admin archives a payment option.
   - Payload: `payment_option_id`, `archived_at`, `admin_user_id`

3 - **PaymentPeriodCreated**
   - Trigger: Admin creates a valid payment period.
   - Payload: `payment_period_id`, `label`, `period_type`, `occurred_at`, `admin_user_id`

4 - **PaymentPeriodArchived**
   - Trigger: Admin archives a payment period.
   - Payload: `payment_period_id`, `archived_at`, `admin_user_id`

5 - **StudentPaymentRecorded**
   - Trigger: Admin creates a payment record for a student and period.
   - Payload: `student_payment_id`, `student_id`, `payment_period_id`, `status`, `occurred_at`, `admin_user_id`

6 - **StudentPaymentStatusChanged**
   - Trigger: Admin updates paid, pending, or overdue status for an existing student payment.
   - Payload: `student_payment_id`, `student_id`, `payment_period_id`, `previous_status`, `new_status`, `occurred_at`, `admin_user_id`

7 - **PaymentSummaryRequested**
   - Trigger: Dashboard or admin screen requests payment counts.
   - Payload: `payment_period_id`, `filters`, `occurred_at`, `admin_user_id`

### Domain Services

1 - **PaymentOptionManagementService**
   - Operations:
     - `create_payment_option(option_data) -> PaymentOption`
     - `update_payment_option(payment_option_id, option_data) -> PaymentOption`
     - `archive_payment_option(payment_option_id) -> PaymentOption`
     - `list_payment_options(active_only: bool) -> list[PaymentOption]`
   - Dependencies:
     - `PaymentOptionRepository`
     - `Clock`

2 - **PaymentPeriodManagementService**
   - Operations:
     - `create_payment_period(period_data) -> PaymentPeriod`
     - `update_payment_period(payment_period_id, period_data) -> PaymentPeriod`
     - `archive_payment_period(payment_period_id) -> PaymentPeriod`
     - `list_payment_periods(active_only: bool) -> list[PaymentPeriod]`
   - Dependencies:
     - `PaymentPeriodRepository`
     - `Clock`

3 - **StudentPaymentTrackingService**
   - Operations:
     - `record_student_payment(payment_data) -> StudentPayment`
     - `update_student_payment(student_payment_id, payment_data) -> StudentPayment`
     - `upsert_student_period_status(student_id, payment_period_id, payment_data) -> StudentPayment`
     - `list_student_payments(student_id, payment_period_id) -> list[StudentPayment]`
   - Dependencies:
     - `StudentPaymentRepository`
     - `PaymentPeriodRepository`
     - `PaymentOptionRepository`
     - `StudentReferenceRepository`
     - `Clock`

4 - **PaymentSummaryService**
   - Operations:
     - `summarize(payment_period_id: optional) -> PaymentStatusSummary`
     - `summarize_for_student(student_id) -> PaymentStatusSummary`
   - Dependencies:
     - `StudentPaymentRepository`
     - `PaymentPeriodRepository`
     - `StudentReferenceRepository`

### Repository Interfaces

1 - **PaymentOptionRepository**
   - Entity: `PaymentOption`
   - Methods:
     - `create(payment_option: PaymentOption) -> PaymentOption`
     - `get_by_id(payment_option_id) -> PaymentOption | None`
     - `list(active_only: bool = true) -> list[PaymentOption]`
     - `save(payment_option: PaymentOption) -> PaymentOption`
     - `archive(payment_option_id, archived_at) -> PaymentOption`

2 - **PaymentPeriodRepository**
   - Entity: `PaymentPeriod`
   - Methods:
     - `create(payment_period: PaymentPeriod) -> PaymentPeriod`
     - `get_by_id(payment_period_id) -> PaymentPeriod | None`
     - `list(active_only: bool = true) -> list[PaymentPeriod]`
     - `save(payment_period: PaymentPeriod) -> PaymentPeriod`
     - `archive(payment_period_id, archived_at) -> PaymentPeriod`

3 - **StudentPaymentRepository**
   - Entity: `StudentPayment`
   - Methods:
     - `create(student_payment: StudentPayment) -> StudentPayment`
     - `get_by_id(student_payment_id) -> StudentPayment | None`
     - `get_by_student_and_period(student_id, payment_period_id) -> StudentPayment | None`
     - `list(student_id: optional, payment_period_id: optional) -> list[StudentPayment]`
     - `save(student_payment: StudentPayment) -> StudentPayment`
     - `count_by_status(payment_period_id: optional) -> PaymentStatusSummary`

4 - **StudentReferenceRepository**
   - Entity: external `Student`
   - Methods:
     - `get_by_id(student_id) -> StudentReference | None`
     - `is_active(student_id) -> bool`
   - Notes:
     - Implemented through the school operations persistence/API boundary during technical design.

### Ubiquitous Language

1 - **Payment Option**: Manual method or payment plan selected when tracking a student payment.
2 - **Payment Period**: Month, term, or custom school-defined period for which payment is tracked.
3 - **Student Payment**: Current manual payment status for a student in a period.
4 - **Paid**: Payment status indicating the student has paid for the period.
5 - **Pending**: Payment status indicating payment is expected but not yet marked paid or overdue.
6 - **Overdue**: Payment status indicating payment is past due.
7 - **Payment Summary**: Counts of student payment records grouped by paid, pending, and overdue.
8 - **Archived Payment Option**: Payment option removed from active selection but kept for historical payment records.
9 - **Archived Period**: Payment period removed from active tracking lists but retained for historical records.
10 - **Student Reference**: Stable identifier for a student record owned by school operations.
11 - **Current Status**: Latest status stored for a student and payment period.

### Story Coverage

1 - **001-manage-payment-options**
   - Covered by `PaymentOption`, `PaymentOptionStatus`, `PaymentOptionManagementService`, `PaymentOptionRepository`, `PaymentOptionCreated`, and `PaymentOptionArchived`.

2 - **002-track-student-payments**
   - Covered by `PaymentPeriod`, `StudentPayment`, `PaymentStatus`, `PaymentPeriodType`, `StudentReference`, `StudentPaymentTrackingService`, `PaymentPeriodRepository`, `StudentPaymentRepository`, and student payment events.

3 - **003-payment-status-summary**
   - Covered by `PaymentSummaryService`, `StudentPaymentRepository.count_by_status`, `PaymentSummaryRequested`, and `PaymentStatus`.
