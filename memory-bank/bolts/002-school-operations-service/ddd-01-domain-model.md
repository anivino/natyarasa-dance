---
stage: model
bolt: 002-school-operations-service
created: 2026-04-26T17:49:35Z
---

## Static Model: 002-school-operations-service

### Bounded Context

The school operations context owns the admin-managed operational records for Natyarasa Dance: programs, dance options, classes, students, assignments, and admin-created registration records. It assumes all write operations are performed by an authenticated admin established by the auth service. It does not own payment tracking, attendance, curriculum, public registration, or student/parent accounts.

### Entities

1 - **Program**: Structured school offering that groups classes by level, age group, and dance focus.
   - Properties: `id`, `title`, `description`, `level`, `age_group`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Title is required.
     - Archived programs are excluded from active program lists by default.
     - Archiving preserves historical class and student assignment references.
     - A program can reference zero or more dance options.

2 - **DanceOption**: Reusable catalog entry for a dance style or option taught by the school.
   - Properties: `id`, `name`, `description`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Name is required.
     - Active dance options are available for class and program selection.
     - Archived dance options remain visible through existing references.
     - Duplicate names should be prevented or surfaced as a validation warning during design.

3 - **DanceClass**: Scheduled class offering administered by the school.
   - Properties: `id`, `name`, `schedule`, `capacity`, `program_id`, `dance_option_id`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Name is required.
     - A class may link to a program, a dance option, or both.
     - Archived classes are excluded from active class counts and active class lists by default.
     - Archiving a class is allowed even when students are assigned; assignments remain visible for history.
     - Capacity, when provided, cannot be negative.

4 - **Student**: Person enrolled, registered, or otherwise tracked by the school.
   - Properties: `id`, `first_name`, `last_name`, `preferred_name`, `contact_email`, `contact_phone`, `guardian_name`, `notes`, `status`, `created_at`, `updated_at`, `archived_at`
   - Business rules:
     - Student name is required.
     - Active student counts derive only from active student records.
     - Duplicate names are allowed when contact details differ.
     - Archived students remain available for historical payment and assignment references.

5 - **StudentAssignment**: Relationship assigning a student to a class and/or program.
   - Properties: `id`, `student_id`, `class_id`, `program_id`, `status`, `created_at`, `updated_at`, `ended_at`
   - Business rules:
     - Assignment belongs to exactly one student.
     - Assignment must reference at least one target: class or program.
     - Active assignments should not be created for archived students.
     - Assignments to archived classes or programs are retained, but new active assignments should use active targets.

6 - **RegistrationRecord**: Admin-created baseline registration information used to create or enrich a student record.
   - Properties: `id`, `student_id`, `source`, `student_name`, `contact_email`, `contact_phone`, `guardian_name`, `requested_program_id`, `requested_class_id`, `notes`, `created_at`, `updated_at`
   - Business rules:
     - Required registration fields must be captured before a student record is created.
     - Public self-registration is not part of this model.
     - Duplicate contact details may be allowed or warned on during design.
     - A registration record can reference the student record created from it.

### Value Objects

1 - **RecordStatus**
   - Properties: `value`
   - Allowed values: `active`, `archived`
   - Constraints:
     - Archived records are excluded from active lists by default.
     - Archived records are retained for historical references.

2 - **StudentName**
   - Properties: `first_name`, `last_name`, `preferred_name`
   - Constraints:
     - At least one displayable name component is required.
     - Display name is derived consistently for lists and search.

3 - **ContactDetails**
   - Properties: `email`, `phone`, `guardian_name`
   - Constraints:
     - Contact details may be partial for existing students, but registration-created students must satisfy required registration fields.
     - Email format must be valid when provided.

4 - **ClassSchedule**
   - Properties: `label`, `day_of_week`, `start_time`, `end_time`, `timezone`
   - Constraints:
     - A human-readable schedule label is required for MVP.
     - Structured schedule fields may be optional if the school uses free-form schedules initially.
     - End time, when provided, must be after start time.

5 - **Capacity**
   - Properties: `value`
   - Constraints:
     - Optional.
     - Must be a non-negative integer when provided.

6 - **ProgramLevel**
   - Properties: `value`
   - Constraints:
     - Required or optional status is decided during technical design based on admin workflow needs.
     - Values should support school-defined labels rather than hard-coded external categories.

7 - **AgeGroup**
   - Properties: `value`
   - Constraints:
     - Values should support human-readable labels used by the school.

### Aggregates

1 - **Program Aggregate**
   - Root: `Program`
   - Members: linked `DanceOption` references
   - Invariants:
     - Program title is required.
     - Program archive does not delete classes, students, or historical links.
     - Active program lists exclude archived records unless explicitly requested.

2 - **DanceOption Aggregate**
   - Root: `DanceOption`
   - Members: none
   - Invariants:
     - Dance option name is required.
     - Archived dance options can remain linked to programs and classes for history.

3 - **Class Aggregate**
   - Root: `DanceClass`
   - Members: optional `Program` reference, optional `DanceOption` reference, `StudentAssignment` references
   - Invariants:
     - Class name is required.
     - Archive does not remove student assignments.
     - Active class counts exclude archived classes.

4 - **Student Aggregate**
   - Root: `Student`
   - Members: `StudentAssignment` records, optional `RegistrationRecord` reference
   - Invariants:
     - Student name is required.
     - Active student counts include only active students.
     - Student archive does not delete assignments or registration history.
     - Assignment changes are saved with the student management workflow.

5 - **Registration Aggregate**
   - Root: `RegistrationRecord`
   - Members: linked `Student`, optional requested `Program`, optional requested `DanceClass`
   - Invariants:
     - Required registration details must be present before creating the student.
     - Registration records are admin-created for MVP.
     - Created student and assignment references must remain traceable from the registration record.

### Domain Events

1 - **ProgramCreated**
   - Trigger: Admin creates a valid program.
   - Payload: `program_id`, `title`, `occurred_at`, `admin_user_id`

2 - **ProgramArchived**
   - Trigger: Admin archives a program.
   - Payload: `program_id`, `archived_at`, `admin_user_id`

3 - **DanceOptionCreated**
   - Trigger: Admin creates a valid dance option.
   - Payload: `dance_option_id`, `name`, `occurred_at`, `admin_user_id`

4 - **DanceOptionArchived**
   - Trigger: Admin archives a dance option.
   - Payload: `dance_option_id`, `archived_at`, `admin_user_id`

5 - **ClassCreated**
   - Trigger: Admin creates a valid class.
   - Payload: `class_id`, `name`, `program_id`, `dance_option_id`, `occurred_at`, `admin_user_id`

6 - **ClassArchived**
   - Trigger: Admin archives a class.
   - Payload: `class_id`, `archived_at`, `admin_user_id`

7 - **StudentCreated**
   - Trigger: Admin creates a valid student record directly or from registration details.
   - Payload: `student_id`, `source`, `occurred_at`, `admin_user_id`

8 - **StudentArchived**
   - Trigger: Admin archives a student record.
   - Payload: `student_id`, `archived_at`, `admin_user_id`

9 - **StudentAssignmentChanged**
   - Trigger: Admin adds, updates, or ends a student assignment.
   - Payload: `student_id`, `assignment_id`, `class_id`, `program_id`, `occurred_at`, `admin_user_id`

10 - **RegistrationRecordCreated**
   - Trigger: Admin records registration information and creates or links a student.
   - Payload: `registration_record_id`, `student_id`, `source`, `occurred_at`, `admin_user_id`

### Domain Services

1 - **ProgramManagementService**
   - Operations:
     - `create_program(program_data) -> Program`
     - `update_program(program_id, program_data) -> Program`
     - `archive_program(program_id) -> Program`
     - `list_programs(active_only: bool) -> list[Program]`
   - Dependencies:
     - `ProgramRepository`
     - `DanceOptionRepository`
     - `Clock`

2 - **DanceOptionManagementService**
   - Operations:
     - `create_dance_option(option_data) -> DanceOption`
     - `update_dance_option(dance_option_id, option_data) -> DanceOption`
     - `archive_dance_option(dance_option_id) -> DanceOption`
     - `list_dance_options(active_only: bool) -> list[DanceOption]`
   - Dependencies:
     - `DanceOptionRepository`
     - `Clock`

3 - **ClassManagementService**
   - Operations:
     - `create_class(class_data) -> DanceClass`
     - `update_class(class_id, class_data) -> DanceClass`
     - `archive_class(class_id) -> DanceClass`
     - `list_classes(active_only: bool) -> list[DanceClass]`
   - Dependencies:
     - `ClassRepository`
     - `ProgramRepository`
     - `DanceOptionRepository`
     - `Clock`

4 - **StudentManagementService**
   - Operations:
     - `create_student(student_data) -> Student`
     - `update_student(student_id, student_data) -> Student`
     - `archive_student(student_id) -> Student`
     - `list_students(active_only: bool) -> list[Student]`
     - `count_active_students() -> int`
     - `assign_student(student_id, assignment_data) -> StudentAssignment`
   - Dependencies:
     - `StudentRepository`
     - `StudentAssignmentRepository`
     - `ClassRepository`
     - `ProgramRepository`
     - `Clock`

5 - **RegistrationManagementService**
   - Operations:
     - `create_student_from_registration(registration_data) -> Student`
     - `create_registration_record(registration_data, student_id) -> RegistrationRecord`
   - Dependencies:
     - `StudentRepository`
     - `RegistrationRecordRepository`
     - `StudentAssignmentRepository`
     - `ClassRepository`
     - `ProgramRepository`
     - `Clock`

6 - **SchoolOperationsSummaryService**
   - Operations:
     - `get_active_student_count() -> int`
     - `get_active_class_count() -> int`
     - `get_active_program_count() -> int`
   - Dependencies:
     - `StudentRepository`
     - `ClassRepository`
     - `ProgramRepository`

### Repository Interfaces

1 - **ProgramRepository**
   - Entity: `Program`
   - Methods:
     - `create(program: Program) -> Program`
     - `get_by_id(program_id) -> Program | None`
     - `list(active_only: bool = true) -> list[Program]`
     - `save(program: Program) -> Program`
     - `archive(program_id, archived_at) -> Program`

2 - **DanceOptionRepository**
   - Entity: `DanceOption`
   - Methods:
     - `create(dance_option: DanceOption) -> DanceOption`
     - `get_by_id(dance_option_id) -> DanceOption | None`
     - `get_by_name(name: str) -> DanceOption | None`
     - `list(active_only: bool = true) -> list[DanceOption]`
     - `save(dance_option: DanceOption) -> DanceOption`
     - `archive(dance_option_id, archived_at) -> DanceOption`

3 - **ClassRepository**
   - Entity: `DanceClass`
   - Methods:
     - `create(dance_class: DanceClass) -> DanceClass`
     - `get_by_id(class_id) -> DanceClass | None`
     - `list(active_only: bool = true) -> list[DanceClass]`
     - `save(dance_class: DanceClass) -> DanceClass`
     - `archive(class_id, archived_at) -> DanceClass`
     - `count_active() -> int`

4 - **StudentRepository**
   - Entity: `Student`
   - Methods:
     - `create(student: Student) -> Student`
     - `get_by_id(student_id) -> Student | None`
     - `list(active_only: bool = true) -> list[Student]`
     - `save(student: Student) -> Student`
     - `archive(student_id, archived_at) -> Student`
     - `count_active() -> int`
     - `find_by_contact(contact_details: ContactDetails) -> list[Student]`

5 - **StudentAssignmentRepository**
   - Entity: `StudentAssignment`
   - Methods:
     - `create(assignment: StudentAssignment) -> StudentAssignment`
     - `get_by_id(assignment_id) -> StudentAssignment | None`
     - `list_for_student(student_id, active_only: bool = false) -> list[StudentAssignment]`
     - `save(assignment: StudentAssignment) -> StudentAssignment`
     - `end_assignment(assignment_id, ended_at) -> StudentAssignment`

6 - **RegistrationRecordRepository**
   - Entity: `RegistrationRecord`
   - Methods:
     - `create(registration_record: RegistrationRecord) -> RegistrationRecord`
     - `get_by_id(registration_record_id) -> RegistrationRecord | None`
     - `list_for_student(student_id) -> list[RegistrationRecord]`
     - `save(registration_record: RegistrationRecord) -> RegistrationRecord`

### Ubiquitous Language

1 - **Admin**: Natyarasa Director/admin authenticated through the auth service.
2 - **Program**: Organized school offering described by title, level, age group, and dance focus.
3 - **Dance Option**: Reusable dance style or option taught by the school.
4 - **Class**: Scheduled instance or offering that students can be assigned to.
5 - **Student**: Person whose enrolment, contact details, and assignments are managed by the school.
6 - **Assignment**: Link between a student and a class and/or program.
7 - **Registration Record**: Admin-entered registration details used to create or support a student record.
8 - **Active Record**: Record currently used in operational lists and counts.
9 - **Archived Record**: Retained record excluded from active lists by default but preserved for history.
10 - **Active Student Count**: Count of students whose status is active.
11 - **Historical Link**: Reference preserved after archive so past assignments, payments, and registration history remain understandable.

### Story Coverage

1 - **001-manage-classes**
   - Covered by `DanceClass`, `ClassSchedule`, `Capacity`, `ClassManagementService`, `ClassRepository`, `ClassCreated`, and `ClassArchived`.

2 - **002-manage-students**
   - Covered by `Student`, `StudentName`, `ContactDetails`, `StudentAssignment`, `StudentManagementService`, `StudentRepository`, `StudentAssignmentRepository`, `StudentCreated`, `StudentArchived`, and `StudentAssignmentChanged`.

3 - **003-manage-programs**
   - Covered by `Program`, `ProgramLevel`, `AgeGroup`, `ProgramManagementService`, `ProgramRepository`, `ProgramCreated`, and `ProgramArchived`.

4 - **004-manage-dance-options**
   - Covered by `DanceOption`, `DanceOptionManagementService`, `DanceOptionRepository`, `DanceOptionCreated`, and `DanceOptionArchived`.

5 - **005-admin-created-registration-records**
   - Covered by `RegistrationRecord`, `RegistrationManagementService`, `RegistrationRecordRepository`, `Student`, and `StudentAssignment`.
