from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.domains.auth.security import SessionTokenGenerator
from backend.app.domains.school_operations.errors import (
    ArchivedReferenceError,
    DuplicateDanceOptionError,
    SchoolRecordNotFoundError,
    SchoolValidationError,
)
from backend.app.domains.school_operations.models import (
    ACTIVE_STATUS,
    AttendanceRecord,
    ClassEnquiry,
    CommunicationReminder,
    ConsentForm,
    DanceClass,
    DanceOption,
    GradeVideo,
    Program,
    RegistrationRecord,
    Student,
    StudentAssignment,
    StudentPortalInvite,
    Teacher,
)
from backend.app.domains.school_operations.repository import (
    AttendanceRecordRepository,
    ClassRepository,
    ClassEnquiryRepository,
    CommunicationReminderRepository,
    ConsentFormRepository,
    DanceOptionRepository,
    GradeVideoRepository,
    ProgramRepository,
    RegistrationRecordRepository,
    StudentAssignmentRepository,
    StudentRepository,
    TeacherRepository,
    archive_record,
)
from backend.app.domains.school_operations.schemas import (
    AnnouncementCreateRequest,
    AttendanceRecordRequest,
    AttendanceRecordUpdateRequest,
    ClassCreateRequest,
    ClassReminderCreateRequest,
    CommunicationReminderUpdateRequest,
    ClassUpdateRequest,
    ClassEnquiryCreateRequest,
    ClassEnquiryUpdateRequest,
    DanceOptionCreateRequest,
    DanceOptionUpdateRequest,
    GradeVideoCreateRequest,
    GradeVideoUpdateRequest,
    ProgramCreateRequest,
    ProgramUpdateRequest,
    RegistrationCreateRequest,
    StudentAssignmentCreateRequest,
    StudentCreateRequest,
    StudentPortalInviteCreateRequest,
    StudentUpdateRequest,
    TeacherCreateRequest,
    TeacherUpdateRequest,
)


class SchoolOperationsService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._programs = ProgramRepository(session)
        self._dance_options = DanceOptionRepository(session)
        self._classes = ClassRepository(session)
        self._students = StudentRepository(session)
        self._attendance_records = AttendanceRecordRepository(session)
        self._teachers = TeacherRepository(session)
        self._enquiries = ClassEnquiryRepository(session)
        self._grade_videos = GradeVideoRepository(session)
        self._consent_forms = ConsentFormRepository(session)
        self._reminders = CommunicationReminderRepository(session)
        self._assignments = StudentAssignmentRepository(session)
        self._registrations = RegistrationRecordRepository(session)
        self._token_generator = SessionTokenGenerator()

    def list_programs(self, active_only: bool = True) -> list[Program]:
        return self._programs.list(active_only=active_only)

    def create_program(self, payload: ProgramCreateRequest) -> Program:
        program = Program(
            title=payload.title.strip(),
            description=payload.description,
            level=payload.level,
            age_group=payload.age_group,
        )
        program.dance_options = self._get_active_dance_options(payload.dance_option_ids)
        return self._commit(self._programs.create(program))

    def update_program(self, program_id: str, payload: ProgramUpdateRequest) -> Program:
        program = self._require_program(program_id)
        changes = payload.model_dump(exclude_unset=True)
        dance_option_ids = changes.pop("dance_option_ids", None)
        for key, value in changes.items():
            setattr(program, key, value.strip() if isinstance(value, str) else value)
        if dance_option_ids is not None:
            program.dance_options = self._get_active_dance_options(dance_option_ids)
        return self._commit(self._programs.save(program))

    def archive_program(self, program_id: str) -> Program:
        program = self._require_program(program_id)
        archive_record(program, self._now())
        return self._commit(self._programs.save(program))

    def list_dance_options(self, active_only: bool = True) -> list[DanceOption]:
        return self._dance_options.list(active_only=active_only)

    def create_dance_option(
        self, payload: DanceOptionCreateRequest
    ) -> DanceOption:
        if self._dance_options.get_by_name(payload.name) is not None:
            raise DuplicateDanceOptionError()

        dance_option = DanceOption(
            name=payload.name.strip(),
            description=payload.description,
        )
        try:
            return self._commit(self._dance_options.create(dance_option))
        except IntegrityError as error:
            self._session.rollback()
            raise DuplicateDanceOptionError() from error

    def update_dance_option(
        self, dance_option_id: str, payload: DanceOptionUpdateRequest
    ) -> DanceOption:
        dance_option = self._require_dance_option(dance_option_id)
        changes = payload.model_dump(exclude_unset=True)
        if "name" in changes:
            existing = self._dance_options.get_by_name(changes["name"])
            if existing is not None and existing.id != dance_option_id:
                raise DuplicateDanceOptionError()
        for key, value in changes.items():
            setattr(dance_option, key, value.strip() if isinstance(value, str) else value)
        try:
            return self._commit(self._dance_options.save(dance_option))
        except IntegrityError as error:
            self._session.rollback()
            raise DuplicateDanceOptionError() from error

    def archive_dance_option(self, dance_option_id: str) -> DanceOption:
        dance_option = self._require_dance_option(dance_option_id)
        archive_record(dance_option, self._now())
        return self._commit(self._dance_options.save(dance_option))

    def list_classes(self, active_only: bool = True) -> list[DanceClass]:
        return self._classes.list(active_only=active_only)

    def create_class(self, payload: ClassCreateRequest) -> DanceClass:
        self._validate_class_references(payload.program_id, payload.dance_option_id)
        dance_class = DanceClass(**payload.model_dump())
        return self._commit(self._classes.create(dance_class))

    def update_class(self, class_id: str, payload: ClassUpdateRequest) -> DanceClass:
        dance_class = self._require_class(class_id)
        changes = payload.model_dump(exclude_unset=True)
        program_id = changes.get("program_id", dance_class.program_id)
        dance_option_id = changes.get("dance_option_id", dance_class.dance_option_id)
        self._validate_class_references(program_id, dance_option_id)
        for key, value in changes.items():
            setattr(dance_class, key, value)
        return self._commit(self._classes.save(dance_class))

    def archive_class(self, class_id: str) -> DanceClass:
        dance_class = self._require_class(class_id)
        archive_record(dance_class, self._now())
        return self._commit(self._classes.save(dance_class))

    def list_students(self, active_only: bool = True) -> list[Student]:
        return self._students.list(active_only=active_only)

    def create_student(self, payload: StudentCreateRequest) -> Student:
        student_data = payload.model_dump(exclude={"assignments"})
        student = self._students.create(Student(**student_data))
        for assignment_payload in payload.assignments:
            self._create_assignment(student, assignment_payload)
        self._create_joining_consent_outbox(student, payload.assignments)
        return self._commit(student)

    def update_student(self, student_id: str, payload: StudentUpdateRequest) -> Student:
        student = self._require_student(student_id)
        changes = payload.model_dump(exclude_unset=True)
        for key, value in changes.items():
            setattr(student, key, value)
        if not any([student.first_name, student.last_name, student.preferred_name]):
            raise SchoolValidationError("Student requires at least one name.")
        return self._commit(self._students.save(student))

    def archive_student(self, student_id: str) -> Student:
        student = self._require_student(student_id)
        archive_record(student, self._now())
        return self._commit(self._students.save(student))

    def list_attendance_records(
        self,
        student_id: str | None = None,
        class_id: str | None = None,
        session_date=None,
    ) -> list[AttendanceRecord]:
        if student_id is not None:
            self._require_student(student_id)
        if class_id is not None:
            self._require_class(class_id)
        return self._attendance_records.list(
            student_id=student_id,
            class_id=class_id,
            session_date=session_date,
        )

    def record_attendance(self, payload: AttendanceRecordRequest) -> AttendanceRecord:
        self._require_active_student(payload.student_id)
        self._require_active_class(payload.class_id)
        attendance_record = self._attendance_records.get_for_session(
            payload.student_id,
            payload.class_id,
            payload.session_date,
        )
        if attendance_record is None:
            attendance_record = AttendanceRecord(**payload.model_dump())
            return self._commit(self._attendance_records.create(attendance_record))

        attendance_record.status = payload.status
        attendance_record.notes = payload.notes
        return self._commit(self._attendance_records.save(attendance_record))

    def update_attendance_record(
        self, attendance_record_id: str, payload: AttendanceRecordUpdateRequest
    ) -> AttendanceRecord:
        attendance_record = self._require_attendance_record(attendance_record_id)
        changes = payload.model_dump(exclude_unset=True)
        student_id = changes.get("student_id", attendance_record.student_id)
        class_id = changes.get("class_id", attendance_record.class_id)
        self._require_active_student(student_id)
        self._require_active_class(class_id)
        for key, value in changes.items():
            setattr(attendance_record, key, value)
        return self._commit(self._attendance_records.save(attendance_record))

    def list_teachers(self, active_only: bool = True) -> list[Teacher]:
        return self._teachers.list(active_only=active_only)

    def create_teacher(self, payload: TeacherCreateRequest) -> Teacher:
        teacher = Teacher(**payload.model_dump())
        return self._commit(self._teachers.create(teacher))

    def update_teacher(self, teacher_id: str, payload: TeacherUpdateRequest) -> Teacher:
        teacher = self._require_teacher(teacher_id)
        changes = payload.model_dump(exclude_unset=True)
        for key, value in changes.items():
            setattr(teacher, key, value)
        if not any([teacher.first_name, teacher.display_name]):
            raise SchoolValidationError("Teacher requires a first name or display name.")
        return self._commit(self._teachers.save(teacher))

    def archive_teacher(self, teacher_id: str) -> Teacher:
        teacher = self._require_teacher(teacher_id)
        archive_record(teacher, self._now())
        return self._commit(self._teachers.save(teacher))

    def create_enquiry(self, payload: ClassEnquiryCreateRequest) -> ClassEnquiry:
        enquiry = self._enquiries.create(ClassEnquiry(**payload.model_dump()))
        self._create_enquiry_reminders(enquiry)
        return self._commit(enquiry)

    def list_enquiries(self) -> list[ClassEnquiry]:
        return self._enquiries.list()

    def update_enquiry(
        self, enquiry_id: str, payload: ClassEnquiryUpdateRequest
    ) -> ClassEnquiry:
        enquiry = self._require_enquiry(enquiry_id)
        changes = payload.model_dump(exclude_unset=True)
        for key, value in changes.items():
            setattr(enquiry, key, value)
        return self._commit(self._enquiries.save(enquiry))

    def list_grade_videos(self, active_only: bool = True) -> list[GradeVideo]:
        return self._grade_videos.list(active_only=active_only)

    def create_grade_video(self, payload: GradeVideoCreateRequest) -> GradeVideo:
        grade_video = GradeVideo(**payload.model_dump())
        return self._commit(self._grade_videos.create(grade_video))

    def update_grade_video(
        self, grade_video_id: str, payload: GradeVideoUpdateRequest
    ) -> GradeVideo:
        grade_video = self._require_grade_video(grade_video_id)
        changes = payload.model_dump(exclude_unset=True)
        for key, value in changes.items():
            setattr(grade_video, key, value)
        return self._commit(self._grade_videos.save(grade_video))

    def archive_grade_video(self, grade_video_id: str) -> GradeVideo:
        grade_video = self._require_grade_video(grade_video_id)
        archive_record(grade_video, self._now())
        return self._commit(self._grade_videos.save(grade_video))

    def list_consent_forms(self) -> list[ConsentForm]:
        return self._consent_forms.list()

    def list_reminders(self) -> list[CommunicationReminder]:
        return self._reminders.list()

    def update_reminder(
        self, reminder_id: str, payload: CommunicationReminderUpdateRequest
    ) -> CommunicationReminder:
        reminder = self._session.get(CommunicationReminder, reminder_id)
        if reminder is None:
            raise SchoolRecordNotFoundError("Reminder")
        reminder.status = payload.status
        if payload.status == "sent":
            reminder.sent_at = self._now()
        return self._commit(reminder)

    def create_class_reminders(
        self, payload: ClassReminderCreateRequest
    ) -> tuple[list[CommunicationReminder], int]:
        dance_class = self._require_active_class(payload.class_id)
        students = self._students.list(active_only=True)
        recipients = [
            student
            for student in students
            if any(
                assignment.class_id == dance_class.id
                and assignment.status == ACTIVE_STATUS
                for assignment in student.assignments
            )
        ]
        subject = payload.subject.strip()
        date_line = (
            f"\nClass date: {payload.session_date.isoformat()}"
            if payload.session_date
            else ""
        )
        message = (
            f"{payload.message.strip()}\n\nClass: {dance_class.name}"
            f"\nSchedule: {dance_class.schedule_label}{date_line}"
        )
        reminders, skipped_count = self._create_student_notification_outbox(
            students=recipients,
            channels=payload.channels,
            subject=subject,
            message=message,
            scheduled_for=payload.scheduled_for,
        )
        self._session.commit()
        return reminders, skipped_count

    def create_announcement(
        self, payload: AnnouncementCreateRequest
    ) -> tuple[list[CommunicationReminder], int]:
        recipients = self._announcement_recipients(payload)
        subject = payload.subject.strip()
        message = (
            f"{payload.message.strip()}\n\n"
            f"Announcement type: {payload.category.strip() or 'general'}"
        )
        reminders, skipped_count = self._create_student_notification_outbox(
            students=recipients,
            channels=payload.channels,
            subject=subject,
            message=message,
            scheduled_for=payload.scheduled_for,
        )
        self._session.commit()
        return reminders, skipped_count

    def create_student_portal_invite(
        self, student_id: str, payload: StudentPortalInviteCreateRequest
    ) -> tuple[str, datetime, list[CommunicationReminder], int]:
        student = self._require_active_student(student_id)
        if not student.contact_email and not student.contact_phone:
            raise SchoolValidationError(
                "Student requires an email or phone before portal invite can be sent."
            )

        now = self._now()
        issued_token = self._token_generator.issue()
        expires_at = now + timedelta(days=payload.expires_in_days)
        invite = StudentPortalInvite(
            student_id=student.id,
            token_hash=issued_token.token_hash,
            expires_at=expires_at,
        )
        self._session.add(invite)
        self._session.flush()

        base_url = payload.base_url.rstrip("/")
        invite_url = f"{base_url}/student?{urlencode({'token': issued_token.raw})}"
        message = (
            "Your Natyarasa student portal is ready. "
            f"Use this secure one-time link to create your password: {invite_url}\n\n"
            "This invite expires automatically. If the link has expired, please contact Natyarasa."
        )
        reminders, skipped_count = self._create_student_notification_outbox(
            students=[student],
            channels=payload.channels,
            subject="Natyarasa student portal invite",
            message=message,
            scheduled_for=None,
        )
        self._session.commit()
        return invite_url, expires_at, reminders, skipped_count

    def assign_student(
        self, student_id: str, payload: StudentAssignmentCreateRequest
    ) -> StudentAssignment:
        student = self._require_student(student_id)
        assignment = self._create_assignment(student, payload)
        return self._commit(assignment)

    def create_registration(
        self, payload: RegistrationCreateRequest
    ) -> tuple[Student, RegistrationRecord]:
        student = self._students.create(Student(**payload.student.model_dump()))
        assignment_payloads = list(payload.assignments)
        if payload.requested_program_id or payload.requested_class_id:
            assignment_payloads.append(
                StudentAssignmentCreateRequest(
                    class_id=payload.requested_class_id,
                    program_id=payload.requested_program_id,
                )
            )
        for assignment_payload in assignment_payloads:
            self._create_assignment(student, assignment_payload)

        registration = RegistrationRecord(
            student_id=student.id,
            source=payload.source,
            student_name=self._student_display_name(student),
            contact_email=student.contact_email,
            contact_phone=student.contact_phone,
            guardian_name=student.guardian_name,
            requested_program_id=payload.requested_program_id,
            requested_class_id=payload.requested_class_id,
            notes=payload.notes,
        )
        self._registrations.create(registration)
        self._session.commit()
        return student, registration

    def list_registration_records(
        self, student_id: str
    ) -> list[RegistrationRecord]:
        self._require_student(student_id)
        return self._registrations.list_for_student(student_id)

    def get_summary(self) -> dict[str, int]:
        return {
            "active_student_count": self._students.count_active(),
            "active_class_count": self._classes.count_active(),
            "active_program_count": self._programs.count_active(),
        }

    def _create_assignment(
        self, student: Student, payload: StudentAssignmentCreateRequest
    ) -> StudentAssignment:
        if student.status != ACTIVE_STATUS:
            raise ArchivedReferenceError("Cannot assign an archived student.")
        self._validate_assignment_references(payload.program_id, payload.class_id)
        assignment = StudentAssignment(
            student_id=student.id,
            class_id=payload.class_id,
            program_id=payload.program_id,
        )
        return self._assignments.create(assignment)

    def _validate_class_references(
        self, program_id: str | None, dance_option_id: str | None
    ) -> None:
        if program_id is not None:
            self._require_active_program(program_id)
        if dance_option_id is not None:
            self._require_active_dance_option(dance_option_id)

    def _validate_assignment_references(
        self, program_id: str | None, class_id: str | None
    ) -> None:
        if program_id is not None:
            self._require_active_program(program_id)
        if class_id is not None:
            self._require_active_class(class_id)

    def _get_active_dance_options(self, dance_option_ids: list[str]) -> list[DanceOption]:
        return [
            self._require_active_dance_option(dance_option_id)
            for dance_option_id in dance_option_ids
        ]

    def _require_program(self, program_id: str) -> Program:
        program = self._programs.get_by_id(program_id)
        if program is None:
            raise SchoolRecordNotFoundError("Program")
        return program

    def _require_active_program(self, program_id: str) -> Program:
        program = self._require_program(program_id)
        if program.status != ACTIVE_STATUS:
            raise ArchivedReferenceError("Referenced program is archived.")
        return program

    def _require_dance_option(self, dance_option_id: str) -> DanceOption:
        dance_option = self._dance_options.get_by_id(dance_option_id)
        if dance_option is None:
            raise SchoolRecordNotFoundError("Dance option")
        return dance_option

    def _require_active_dance_option(self, dance_option_id: str) -> DanceOption:
        dance_option = self._require_dance_option(dance_option_id)
        if dance_option.status != ACTIVE_STATUS:
            raise ArchivedReferenceError("Referenced dance option is archived.")
        return dance_option

    def _require_class(self, class_id: str) -> DanceClass:
        dance_class = self._classes.get_by_id(class_id)
        if dance_class is None:
            raise SchoolRecordNotFoundError("Class")
        return dance_class

    def _require_active_class(self, class_id: str) -> DanceClass:
        dance_class = self._require_class(class_id)
        if dance_class.status != ACTIVE_STATUS:
            raise ArchivedReferenceError("Referenced class is archived.")
        return dance_class

    def _require_student(self, student_id: str) -> Student:
        student = self._students.get_by_id(student_id)
        if student is None:
            raise SchoolRecordNotFoundError("Student")
        return student

    def _require_active_student(self, student_id: str) -> Student:
        student = self._require_student(student_id)
        if student.status != ACTIVE_STATUS:
            raise ArchivedReferenceError("Referenced student is archived.")
        return student

    def _require_attendance_record(self, attendance_record_id: str) -> AttendanceRecord:
        attendance_record = self._attendance_records.get_by_id(attendance_record_id)
        if attendance_record is None:
            raise SchoolRecordNotFoundError("Attendance record")
        return attendance_record

    def _require_teacher(self, teacher_id: str) -> Teacher:
        teacher = self._teachers.get_by_id(teacher_id)
        if teacher is None:
            raise SchoolRecordNotFoundError("Teacher")
        return teacher

    def _require_enquiry(self, enquiry_id: str) -> ClassEnquiry:
        enquiry = self._enquiries.get_by_id(enquiry_id)
        if enquiry is None:
            raise SchoolRecordNotFoundError("Class enquiry")
        return enquiry

    def _require_grade_video(self, grade_video_id: str) -> GradeVideo:
        grade_video = self._grade_videos.get_by_id(grade_video_id)
        if grade_video is None:
            raise SchoolRecordNotFoundError("Grade video")
        return grade_video

    def _create_joining_consent_outbox(
        self,
        student: Student,
        assignments: list[StudentAssignmentCreateRequest],
    ) -> None:
        delivery_methods = self._delivery_methods(student.contact_email, student.contact_phone)
        if not delivery_methods:
            return

        class_id = assignments[0].class_id if assignments else None
        consent_form = self._consent_forms.create(
            ConsentForm(
                student_id=student.id,
                class_id=class_id,
                recipient_email=student.contact_email,
                recipient_phone=student.contact_phone,
                delivery_methods=",".join(delivery_methods),
                sent_at=self._now(),
            )
        )

        subject = "Natyarasa joining consent form"
        message = (
            f"Please review and sign the joining consent form for "
            f"{self._student_display_name(student)}."
        )
        if student.contact_email:
            self._reminders.create(
                CommunicationReminder(
                    student_id=student.id,
                    channel="email",
                    recipient=student.contact_email,
                    subject=subject,
                    message=message,
                    status="pending_provider",
                )
            )
        if student.contact_phone:
            self._reminders.create(
                CommunicationReminder(
                    student_id=student.id,
                    channel="whatsapp",
                    recipient=student.contact_phone,
                    subject=subject,
                    message=message,
                    status="pending_provider",
                )
            )
        consent_form.status = "sent_pending_signature"

    def _create_enquiry_reminders(self, enquiry: ClassEnquiry) -> None:
        subject = "New Natyarasa class enquiry"
        message = f"Follow up with {enquiry.student_name} about {enquiry.interested_class or 'classes'}."
        if enquiry.contact_email:
            self._reminders.create(
                CommunicationReminder(
                    enquiry_id=enquiry.id,
                    channel="email",
                    recipient=enquiry.contact_email,
                    subject=subject,
                    message=message,
                    status="pending_provider",
                )
            )
        if enquiry.contact_phone:
            self._reminders.create(
                CommunicationReminder(
                    enquiry_id=enquiry.id,
                    channel="whatsapp",
                    recipient=enquiry.contact_phone,
                    subject=subject,
                    message=message,
                    status="pending_provider",
                )
            )

    def _announcement_recipients(
        self, payload: AnnouncementCreateRequest
    ) -> list[Student]:
        if payload.audience == "all_students":
            return self._students.list(active_only=True)

        if payload.audience == "class":
            dance_class = self._require_active_class(payload.class_id or "")
            return [
                student
                for student in self._students.list(active_only=True)
                if any(
                    assignment.class_id == dance_class.id
                    and assignment.status == ACTIVE_STATUS
                    for assignment in student.assignments
                )
            ]

        seen_ids = set()
        students = []
        for student_id in payload.student_ids:
            if student_id in seen_ids:
                continue
            seen_ids.add(student_id)
            students.append(self._require_active_student(student_id))
        return students

    def _create_student_notification_outbox(
        self,
        students: list[Student],
        channels: list[str],
        subject: str,
        message: str,
        scheduled_for: datetime | None,
    ) -> tuple[list[CommunicationReminder], int]:
        reminders: list[CommunicationReminder] = []
        skipped_count = 0
        for student in students:
            created_for_student = False
            if "email" in channels and student.contact_email:
                reminders.append(
                    self._reminders.create(
                        CommunicationReminder(
                            student_id=student.id,
                            channel="email",
                            recipient=student.contact_email,
                            subject=subject,
                            message=message,
                            scheduled_for=scheduled_for,
                            status="ready_to_send",
                        )
                    )
                )
                created_for_student = True
            if "whatsapp" in channels and student.contact_phone:
                reminders.append(
                    self._reminders.create(
                        CommunicationReminder(
                            student_id=student.id,
                            channel="whatsapp",
                            recipient=student.contact_phone,
                            subject=subject,
                            message=message,
                            scheduled_for=scheduled_for,
                            status="ready_to_send",
                        )
                    )
                )
                created_for_student = True
            if not created_for_student:
                skipped_count += 1
        return reminders, skipped_count

    def _delivery_methods(self, email: str | None, phone: str | None) -> list[str]:
        methods = []
        if email:
            methods.append("email")
        if phone:
            methods.append("whatsapp")
        return methods

    def _commit(self, record):
        self._session.commit()
        return record

    def _now(self) -> datetime:
        return datetime.now(UTC)

    def _student_display_name(self, student: Student) -> str:
        names = [student.preferred_name, student.first_name, student.last_name]
        return " ".join(name for name in names if name).strip()
