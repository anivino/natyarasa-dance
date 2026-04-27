---
stage: design
bolt: 002-school-operations-service
created: 2026-04-26T17:52:19Z
---

## Technical Design: 002-school-operations-service

### Architecture Pattern

Use the existing backend domain/service/repository pattern for FastAPI. The school operations backend will be implemented as a feature domain with explicit API schemas, service-layer business rules, SQLAlchemy repositories, and Alembic migrations.

Rationale:

1 - The project standards already define a feature-oriented backend under domain modules.
2 - The domain is CRUD-heavy but still has business rules around archive behavior, active counts, assignments, and registration-created students.
3 - Repository boundaries keep persistence and future query optimization separate from API contracts.
4 - The auth ADRs require protected backend APIs, so security belongs at the FastAPI boundary and service calls should receive the authenticated admin context when needed for events/logging.

### Layer Structure

```text
┌─────────────────────────────────────┐
│ Presentation                         │ FastAPI routes, request/response schemas, auth dependency
├─────────────────────────────────────┤
│ Application                          │ Use-case services for CRUD, archive, assignment, summaries
├─────────────────────────────────────┤
│ Domain                               │ Entity rules, domain errors, status and validation concepts
├─────────────────────────────────────┤
│ Infrastructure                       │ SQLAlchemy models, repositories, Alembic migration
└─────────────────────────────────────┘
```

Layer responsibilities:

1 - **Presentation**
   - Expose protected admin REST endpoints.
   - Validate request shapes with Pydantic schemas.
   - Normalize domain errors into structured API errors.
   - Depend on auth session validation from the auth service.

2 - **Application**
   - Coordinate repository calls and business workflows.
   - Enforce cross-entity rules such as assignment targets and active-only references.
   - Provide dashboard summary counts.
   - Use transactions for multi-record registration and assignment workflows.

3 - **Domain**
   - Define allowed statuses and core business invariants.
   - Define expected domain failures: missing required fields, not found, archived reference, duplicate dance option name, invalid assignment, invalid schedule, invalid capacity.

4 - **Infrastructure**
   - Persist records in PostgreSQL through SQLAlchemy.
   - Add indexes for active-list and lookup paths.
   - Use Alembic for schema creation and future changes.

### API Design

All endpoints are under `/admin/school`. All endpoints require a valid admin session cookie using the auth service's protected route dependency.

1 - **Programs**
   - `GET /admin/school/programs`
     - Query: `active_only: bool = true`
     - Response: `ProgramListResponse`
   - `POST /admin/school/programs`
     - Request: `ProgramCreateRequest`
     - Response: `ProgramResponse`
   - `PATCH /admin/school/programs/{program_id}`
     - Request: `ProgramUpdateRequest`
     - Response: `ProgramResponse`
   - `POST /admin/school/programs/{program_id}/archive`
     - Request: none
     - Response: `ProgramResponse`

2 - **Dance Options**
   - `GET /admin/school/dance-options`
     - Query: `active_only: bool = true`
     - Response: `DanceOptionListResponse`
   - `POST /admin/school/dance-options`
     - Request: `DanceOptionCreateRequest`
     - Response: `DanceOptionResponse`
   - `PATCH /admin/school/dance-options/{dance_option_id}`
     - Request: `DanceOptionUpdateRequest`
     - Response: `DanceOptionResponse`
   - `POST /admin/school/dance-options/{dance_option_id}/archive`
     - Request: none
     - Response: `DanceOptionResponse`

3 - **Classes**
   - `GET /admin/school/classes`
     - Query: `active_only: bool = true`
     - Response: `ClassListResponse`
   - `POST /admin/school/classes`
     - Request: `ClassCreateRequest`
     - Response: `ClassResponse`
   - `PATCH /admin/school/classes/{class_id}`
     - Request: `ClassUpdateRequest`
     - Response: `ClassResponse`
   - `POST /admin/school/classes/{class_id}/archive`
     - Request: none
     - Response: `ClassResponse`

4 - **Students**
   - `GET /admin/school/students`
     - Query: `active_only: bool = true`
     - Response: `StudentListResponse`
   - `POST /admin/school/students`
     - Request: `StudentCreateRequest`
     - Response: `StudentResponse`
   - `PATCH /admin/school/students/{student_id}`
     - Request: `StudentUpdateRequest`
     - Response: `StudentResponse`
   - `POST /admin/school/students/{student_id}/archive`
     - Request: none
     - Response: `StudentResponse`
   - `POST /admin/school/students/{student_id}/assignments`
     - Request: `StudentAssignmentCreateRequest`
     - Response: `StudentAssignmentResponse`

5 - **Registration Records**
   - `POST /admin/school/registrations`
     - Request: `RegistrationCreateRequest`
     - Response: `RegistrationCreatedResponse`
     - Behavior: creates a student, optional assignments, and a registration record in one transaction.
   - `GET /admin/school/students/{student_id}/registrations`
     - Query: none
     - Response: `RegistrationRecordListResponse`

6 - **Summary**
   - `GET /admin/school/summary`
     - Query: none
     - Response: `SchoolOperationsSummaryResponse`
     - Fields: `active_student_count`, `active_class_count`, `active_program_count`

### API Schemas

1 - **ProgramCreateRequest**
   - Fields: `title`, `description`, `level`, `age_group`, `dance_option_ids`
   - Validation: `title` is required and non-empty; `dance_option_ids` must reference active dance options.

2 - **DanceOptionCreateRequest**
   - Fields: `name`, `description`
   - Validation: `name` is required and unique among active and archived records by normalized name.

3 - **ClassCreateRequest**
   - Fields: `name`, `schedule_label`, `day_of_week`, `start_time`, `end_time`, `timezone`, `capacity`, `program_id`, `dance_option_id`
   - Validation: `name` and `schedule_label` are required; `capacity` must be non-negative; at least one of `program_id` or `dance_option_id` should be provided for useful classification.

4 - **StudentCreateRequest**
   - Fields: `first_name`, `last_name`, `preferred_name`, `contact_email`, `contact_phone`, `guardian_name`, `notes`, `assignments`
   - Validation: at least one displayable name field is required; `contact_email` must be valid when present.

5 - **StudentAssignmentCreateRequest**
   - Fields: `class_id`, `program_id`
   - Validation: at least one target is required; targets must exist and be active for new assignments.

6 - **RegistrationCreateRequest**
   - Fields: `student`, `requested_program_id`, `requested_class_id`, `notes`, `source`
   - Validation: student name and at least one contact method or guardian name are required for registration-created students.

7 - **Response Fields**
   - All primary responses include `id`, display fields, `status`, `created_at`, `updated_at`, and `archived_at` where applicable.
   - Student responses include current assignments.
   - Class, program, and dance option responses include linked record summaries where useful for admin lists.

### Data Persistence

Use PostgreSQL tables created through Alembic. Use UUID primary keys unless the existing backend standard requires another generated identifier during implementation.

1 - **programs**
   - Columns: `id`, `title`, `description`, `level`, `age_group`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: many-to-many with `dance_options` through `program_dance_options`; one-to-many with `classes`; referenced by `student_assignments` and `registration_records`.
   - Indexes: `status`, `title`.

2 - **dance_options**
   - Columns: `id`, `name`, `normalized_name`, `description`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: many-to-many with `programs`; one-to-many optional reference from `classes`.
   - Indexes: unique `normalized_name`, `status`.

3 - **program_dance_options**
   - Columns: `program_id`, `dance_option_id`, `created_at`
   - Relationships: joins `programs` and `dance_options`.
   - Indexes: composite primary key or unique constraint on `program_id`, `dance_option_id`.

4 - **classes**
   - Columns: `id`, `name`, `schedule_label`, `day_of_week`, `start_time`, `end_time`, `timezone`, `capacity`, `program_id`, `dance_option_id`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: optional many-to-one to `programs`; optional many-to-one to `dance_options`; one-to-many with `student_assignments`; referenced by `registration_records`.
   - Indexes: `status`, `program_id`, `dance_option_id`.

5 - **students**
   - Columns: `id`, `first_name`, `last_name`, `preferred_name`, `contact_email`, `contact_phone`, `guardian_name`, `notes`, `status`, `created_at`, `updated_at`, `archived_at`
   - Relationships: one-to-many with `student_assignments`; one-to-many with `registration_records`.
   - Indexes: `status`, `last_name`, `contact_email`.

6 - **student_assignments**
   - Columns: `id`, `student_id`, `class_id`, `program_id`, `status`, `created_at`, `updated_at`, `ended_at`
   - Relationships: many-to-one to `students`; optional many-to-one to `classes`; optional many-to-one to `programs`.
   - Indexes: `student_id`, `class_id`, `program_id`, `status`.

7 - **registration_records**
   - Columns: `id`, `student_id`, `source`, `student_name`, `contact_email`, `contact_phone`, `guardian_name`, `requested_program_id`, `requested_class_id`, `notes`, `created_at`, `updated_at`
   - Relationships: many-to-one to `students`; optional many-to-one to `programs`; optional many-to-one to `classes`.
   - Indexes: `student_id`, `contact_email`, `requested_program_id`, `requested_class_id`.

### Archive Design

1 - Use `status = archived` plus `archived_at` for programs, dance options, classes, and students.
2 - Do not physically delete school operations records through MVP APIs.
3 - Default list endpoints filter to `status = active`.
4 - Provide `active_only=false` where admin screens need historical visibility.
5 - Preserve foreign keys when referenced records are archived.

### Validation Rules

1 - Required names:
   - Program title is required.
   - Dance option name is required.
   - Class name and schedule label are required.
   - Student must have at least one displayable name value.

2 - References:
   - New assignments require at least one of class or program.
   - New assignments cannot target archived students.
   - New assignments should use active class and program targets.
   - Existing historical assignments remain valid when targets are later archived.

3 - Duplicate handling:
   - Dance option normalized name is unique to prevent duplicate catalog entries.
   - Student duplicate names are allowed.
   - Registration duplicate contact details are allowed for MVP but should return candidate matches in a future enhancement rather than blocking.

4 - Numeric and schedule validation:
   - Capacity must be non-negative when provided.
   - End time must be after start time when both are provided.

### Security Design

1 - **Authentication**
   - All `/admin/school/*` endpoints require the auth service session validation dependency.
   - Session is backed by PostgreSQL server-side sessions per ADR-002.

2 - **Authorization**
   - MVP has a single admin capability level.
   - The authenticated admin identity is used for protected access and event/log context, not for role branching.

3 - **Data Protection**
   - Never log session tokens or raw credentials.
   - Avoid logging student notes and registration free text.
   - Return user-safe API errors with stable error codes.

4 - **Input Boundaries**
   - Use Pydantic schemas for boundary validation.
   - Services re-check business invariants before persistence.

### NFR Implementation

1 - **Performance**
   - Use indexed `status` columns for active lists and counts.
   - Use database counts for summary metrics instead of loading rows.
   - Keep MVP list endpoints simple; add pagination when list sizes grow beyond school-scale needs.

2 - **Reliability**
   - Use database transactions for registration-created student workflows and assignment creation.
   - Keep archive operations idempotent where practical: archiving an already archived record returns the archived record.

3 - **Scalability**
   - Repository APIs isolate query implementation so pagination, search, and optimized projections can be added later.
   - Tables use relational references to support payment service integration.

4 - **Maintainability**
   - Keep schemas explicit at the FastAPI boundary.
   - Keep domain errors separate from HTTP exceptions.
   - Keep tests focused on service rules and protected API behavior.

### Error Handling

1 - **Validation Failure**
   - HTTP status: `422 Unprocessable Entity`
   - Code: `validation_error`
   - Response: field-level or rule-level user-safe message.

2 - **Missing Record**
   - HTTP status: `404 Not Found`
   - Code: `school_record_not_found`
   - Response: requested record was not found.

3 - **Archived Reference**
   - HTTP status: `409 Conflict`
   - Code: `archived_reference`
   - Response: new records or assignments must use active referenced records.

4 - **Duplicate Dance Option**
   - HTTP status: `409 Conflict`
   - Code: `duplicate_dance_option`
   - Response: dance option name already exists.

5 - **Invalid Assignment**
   - HTTP status: `422 Unprocessable Entity`
   - Code: `invalid_student_assignment`
   - Response: assignment requires an active student and at least one active target.

6 - **Unauthenticated**
   - HTTP status: `401 Unauthorized`
   - Code: inherited from auth protected-session design.
   - Response: user-safe auth failure.

### External Dependencies

1 - **Auth Service**
   - Purpose: validate admin session before school operations APIs run.
   - Integration: FastAPI dependency using the server-side session model from auth.

2 - **PostgreSQL**
   - Purpose: system of record for operational data.
   - Integration: SQLAlchemy repositories and Alembic migrations.

3 - **Admin UI**
   - Purpose: consume protected REST APIs for dashboard and management screens.
   - Integration: Next.js calls FastAPI endpoints with admin session cookie.

4 - **Payment Service**
   - Purpose: future payment records will reference students.
   - Integration: relational student identifiers exposed by student APIs and repositories.

### Implementation Plan

1 - Add `school_operations` backend domain module with models, schemas, repositories, services, routes, and errors.
2 - Add Alembic migration for school operations tables and indexes.
3 - Wire routes into the FastAPI application under the admin API prefix.
4 - Reuse auth protected-session dependency for every route.
5 - Add service tests for validation, archive behavior, active counts, assignments, and registration-created students.
6 - Add route tests for protected access and CRUD/archive contracts.

### Story Coverage

1 - **001-manage-classes**
   - Covered by class API endpoints, `classes` table, archive design, and class validation rules.

2 - **002-manage-students**
   - Covered by student API endpoints, `students` and `student_assignments` tables, assignment validation, and active student count summary.

3 - **003-manage-programs**
   - Covered by program API endpoints, `programs` table, program archive behavior, and program validation.

4 - **004-manage-dance-options**
   - Covered by dance option API endpoints, `dance_options` and `program_dance_options` tables, unique normalized names, and active option listing.

5 - **005-admin-created-registration-records**
   - Covered by registration API endpoint, transactional student creation, `registration_records` table, and optional assignment creation.
