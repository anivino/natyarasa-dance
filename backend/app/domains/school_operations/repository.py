from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from backend.app.domains.school_operations.models import (
    ACTIVE_STATUS,
    ARCHIVED_STATUS,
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
    Teacher,
)


def normalize_name(value: str) -> str:
    return " ".join(value.strip().lower().split())


class ProgramRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, program: Program) -> Program:
        self._session.add(program)
        self._session.flush()
        return program

    def get_by_id(self, program_id: str) -> Program | None:
        return self._session.get(Program, program_id)

    def list(self, active_only: bool = True) -> list[Program]:
        statement = select(Program).options(selectinload(Program.dance_options))
        if active_only:
            statement = statement.where(Program.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(Program.title)))

    def save(self, program: Program) -> Program:
        self._session.add(program)
        self._session.flush()
        return program

    def count_active(self) -> int:
        statement = select(func.count()).select_from(Program).where(
            Program.status == ACTIVE_STATUS
        )
        return int(self._session.scalar(statement) or 0)


class DanceOptionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, dance_option: DanceOption) -> DanceOption:
        dance_option.normalized_name = normalize_name(dance_option.name)
        self._session.add(dance_option)
        self._session.flush()
        return dance_option

    def get_by_id(self, dance_option_id: str) -> DanceOption | None:
        return self._session.get(DanceOption, dance_option_id)

    def get_by_name(self, name: str) -> DanceOption | None:
        statement = select(DanceOption).where(
            DanceOption.normalized_name == normalize_name(name)
        )
        return self._session.scalar(statement)

    def list(self, active_only: bool = True) -> list[DanceOption]:
        statement = select(DanceOption)
        if active_only:
            statement = statement.where(DanceOption.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(DanceOption.name)))

    def save(self, dance_option: DanceOption) -> DanceOption:
        dance_option.normalized_name = normalize_name(dance_option.name)
        self._session.add(dance_option)
        self._session.flush()
        return dance_option


class ClassRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, dance_class: DanceClass) -> DanceClass:
        self._session.add(dance_class)
        self._session.flush()
        return dance_class

    def get_by_id(self, class_id: str) -> DanceClass | None:
        return self._session.get(DanceClass, class_id)

    def list(self, active_only: bool = True) -> list[DanceClass]:
        statement = select(DanceClass).options(
            selectinload(DanceClass.program),
            selectinload(DanceClass.dance_option),
        )
        if active_only:
            statement = statement.where(DanceClass.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(DanceClass.name)))

    def save(self, dance_class: DanceClass) -> DanceClass:
        self._session.add(dance_class)
        self._session.flush()
        return dance_class

    def count_active(self) -> int:
        statement = select(func.count()).select_from(DanceClass).where(
            DanceClass.status == ACTIVE_STATUS
        )
        return int(self._session.scalar(statement) or 0)


class StudentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, student: Student) -> Student:
        self._session.add(student)
        self._session.flush()
        return student

    def get_by_id(self, student_id: str) -> Student | None:
        return self._session.get(Student, student_id)

    def list(self, active_only: bool = True) -> list[Student]:
        statement = select(Student).options(
            selectinload(Student.assignments).selectinload(
                StudentAssignment.dance_class
            ),
            selectinload(Student.assignments).selectinload(StudentAssignment.program),
        )
        if active_only:
            statement = statement.where(Student.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(Student.last_name)))

    def save(self, student: Student) -> Student:
        self._session.add(student)
        self._session.flush()
        return student

    def count_active(self) -> int:
        statement = select(func.count()).select_from(Student).where(
            Student.status == ACTIVE_STATUS
        )
        return int(self._session.scalar(statement) or 0)


class AttendanceRecordRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, attendance_record: AttendanceRecord) -> AttendanceRecord:
        self._session.add(attendance_record)
        self._session.flush()
        return attendance_record

    def get_by_id(self, attendance_record_id: str) -> AttendanceRecord | None:
        return self._session.get(AttendanceRecord, attendance_record_id)

    def get_for_session(
        self, student_id: str, class_id: str, session_date
    ) -> AttendanceRecord | None:
        statement = select(AttendanceRecord).where(
            AttendanceRecord.student_id == student_id,
            AttendanceRecord.class_id == class_id,
            AttendanceRecord.session_date == session_date,
        )
        return self._session.scalar(statement)

    def list(
        self,
        student_id: str | None = None,
        class_id: str | None = None,
        session_date=None,
    ) -> list[AttendanceRecord]:
        statement = select(AttendanceRecord).options(
            selectinload(AttendanceRecord.student),
            selectinload(AttendanceRecord.dance_class),
        )
        if student_id is not None:
            statement = statement.where(AttendanceRecord.student_id == student_id)
        if class_id is not None:
            statement = statement.where(AttendanceRecord.class_id == class_id)
        if session_date is not None:
            statement = statement.where(AttendanceRecord.session_date == session_date)
        return list(
            self._session.scalars(
                statement.order_by(
                    AttendanceRecord.session_date.desc(),
                    AttendanceRecord.created_at.desc(),
                )
            )
        )

    def save(self, attendance_record: AttendanceRecord) -> AttendanceRecord:
        self._session.add(attendance_record)
        self._session.flush()
        return attendance_record


class TeacherRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, teacher: Teacher) -> Teacher:
        self._session.add(teacher)
        self._session.flush()
        return teacher

    def get_by_id(self, teacher_id: str) -> Teacher | None:
        return self._session.get(Teacher, teacher_id)

    def list(self, active_only: bool = True) -> list[Teacher]:
        statement = select(Teacher)
        if active_only:
            statement = statement.where(Teacher.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(Teacher.last_name)))

    def save(self, teacher: Teacher) -> Teacher:
        self._session.add(teacher)
        self._session.flush()
        return teacher


class ClassEnquiryRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, enquiry: ClassEnquiry) -> ClassEnquiry:
        self._session.add(enquiry)
        self._session.flush()
        return enquiry

    def get_by_id(self, enquiry_id: str) -> ClassEnquiry | None:
        return self._session.get(ClassEnquiry, enquiry_id)

    def list(self) -> list[ClassEnquiry]:
        statement = select(ClassEnquiry).order_by(ClassEnquiry.created_at.desc())
        return list(self._session.scalars(statement))

    def save(self, enquiry: ClassEnquiry) -> ClassEnquiry:
        self._session.add(enquiry)
        self._session.flush()
        return enquiry


class GradeVideoRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, grade_video: GradeVideo) -> GradeVideo:
        self._session.add(grade_video)
        self._session.flush()
        return grade_video

    def get_by_id(self, grade_video_id: str) -> GradeVideo | None:
        return self._session.get(GradeVideo, grade_video_id)

    def list(self, active_only: bool = True) -> list[GradeVideo]:
        statement = select(GradeVideo)
        if active_only:
            statement = statement.where(GradeVideo.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(GradeVideo.grade)))

    def save(self, grade_video: GradeVideo) -> GradeVideo:
        self._session.add(grade_video)
        self._session.flush()
        return grade_video


class ConsentFormRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, consent_form: ConsentForm) -> ConsentForm:
        self._session.add(consent_form)
        self._session.flush()
        return consent_form

    def list(self) -> list[ConsentForm]:
        statement = select(ConsentForm).order_by(ConsentForm.created_at.desc())
        return list(self._session.scalars(statement))


class CommunicationReminderRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, reminder: CommunicationReminder) -> CommunicationReminder:
        self._session.add(reminder)
        self._session.flush()
        return reminder

    def list(self) -> list[CommunicationReminder]:
        statement = select(CommunicationReminder).order_by(
            CommunicationReminder.created_at.desc()
        )
        return list(self._session.scalars(statement))


class StudentAssignmentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, assignment: StudentAssignment) -> StudentAssignment:
        self._session.add(assignment)
        self._session.flush()
        return assignment


class RegistrationRecordRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, registration_record: RegistrationRecord) -> RegistrationRecord:
        self._session.add(registration_record)
        self._session.flush()
        return registration_record

    def list_for_student(self, student_id: str) -> list[RegistrationRecord]:
        statement = (
            select(RegistrationRecord)
            .where(RegistrationRecord.student_id == student_id)
            .order_by(RegistrationRecord.created_at.desc())
        )
        return list(self._session.scalars(statement))


def archive_record(record: object, archived_at) -> object:
    setattr(record, "status", ARCHIVED_STATUS)
    setattr(record, "archived_at", archived_at)
    return record
