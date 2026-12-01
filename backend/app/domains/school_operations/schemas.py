from datetime import date, datetime

from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class ProgramBase(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    level: str | None = Field(default=None, max_length=120)
    age_group: str | None = Field(default=None, max_length=120)
    dance_option_ids: list[str] = Field(default_factory=list)


class ProgramCreateRequest(ProgramBase):
    title: str = Field(min_length=1, max_length=200)


class ProgramUpdateRequest(ProgramBase):
    pass


class DanceOptionCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class DanceOptionUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class ClassBase(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    schedule_label: str | None = Field(default=None, max_length=300)
    day_of_week: str | None = Field(default=None, max_length=32)
    start_time: str | None = Field(default=None, max_length=16)
    end_time: str | None = Field(default=None, max_length=16)
    timezone: str | None = Field(default=None, max_length=80)
    capacity: int | None = Field(default=None, ge=0)
    program_id: str | None = None
    dance_option_id: str | None = None


class ClassCreateRequest(ClassBase):
    name: str = Field(min_length=1, max_length=200)
    schedule_label: str = Field(min_length=1, max_length=300)


class ClassUpdateRequest(ClassBase):
    pass


class StudentAssignmentCreateRequest(BaseModel):
    class_id: str | None = None
    program_id: str | None = None

    @model_validator(mode="after")
    def require_target(self) -> "StudentAssignmentCreateRequest":
        if self.class_id is None and self.program_id is None:
            raise ValueError("Assignment requires a class or program.")
        return self


class StudentBase(BaseModel):
    first_name: str | None = Field(default=None, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    preferred_name: str | None = Field(default=None, max_length=120)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(default=None, max_length=80)
    guardian_name: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def require_name(self) -> "StudentBase":
        if not any([self.first_name, self.last_name, self.preferred_name]):
            raise ValueError("Student requires at least one name.")
        return self


class StudentCreateRequest(StudentBase):
    assignments: list[StudentAssignmentCreateRequest] = Field(default_factory=list)


class StudentUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    preferred_name: str | None = Field(default=None, max_length=120)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(default=None, max_length=80)
    guardian_name: str | None = Field(default=None, max_length=200)
    notes: str | None = Field(default=None, max_length=4000)


class TeacherBase(BaseModel):
    first_name: str | None = Field(default=None, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    display_name: str | None = Field(default=None, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=80)
    specialities: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def require_name(self) -> "TeacherBase":
        if not any([self.first_name, self.display_name]):
            raise ValueError("Teacher requires a first name or display name.")
        return self


class TeacherCreateRequest(TeacherBase):
    first_name: str = Field(min_length=1, max_length=120)


class TeacherUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    display_name: str | None = Field(default=None, max_length=200)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=80)
    specialities: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=2000)


class ClassEnquiryCreateRequest(BaseModel):
    student_name: str = Field(min_length=1, max_length=300)
    guardian_name: str | None = Field(default=None, max_length=200)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(default=None, max_length=80)
    interested_class: str | None = Field(default=None, max_length=200)
    student_age: str | None = Field(default=None, max_length=40)
    message: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def require_contact(self) -> "ClassEnquiryCreateRequest":
        if not any([self.contact_email, self.contact_phone]):
            raise ValueError("Class enquiry requires email or phone.")
        return self


class ClassEnquiryUpdateRequest(BaseModel):
    status: str | None = Field(default=None, max_length=32)


class GradeVideoCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    grade: str = Field(min_length=1, max_length=120)
    video_url: str = Field(min_length=1, max_length=1000)
    description: str | None = Field(default=None, max_length=2000)


class GradeVideoUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    grade: str | None = Field(default=None, min_length=1, max_length=120)
    video_url: str | None = Field(default=None, min_length=1, max_length=1000)
    description: str | None = Field(default=None, max_length=2000)


class AttendanceRecordRequest(BaseModel):
    student_id: str
    class_id: str
    session_date: date
    status: str = Field(default="present", min_length=1, max_length=32)
    notes: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_status(self) -> "AttendanceRecordRequest":
        allowed = {"present", "absent", "late", "excused"}
        if self.status not in allowed:
            raise ValueError("Attendance status must be present, absent, late, or excused.")
        return self


class AttendanceRecordUpdateRequest(BaseModel):
    student_id: str | None = None
    class_id: str | None = None
    session_date: date | None = None
    status: str | None = Field(default=None, min_length=1, max_length=32)
    notes: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_status(self) -> "AttendanceRecordUpdateRequest":
        allowed = {"present", "absent", "late", "excused"}
        if self.status is not None and self.status not in allowed:
            raise ValueError("Attendance status must be present, absent, late, or excused.")
        return self


class CommunicationChannelRequest(BaseModel):
    channels: list[str] = Field(default_factory=lambda: ["email", "whatsapp"])

    @model_validator(mode="after")
    def validate_channels(self) -> "CommunicationChannelRequest":
        allowed = {"email", "whatsapp"}
        if not self.channels:
            raise ValueError("Select at least one notification channel.")
        invalid = sorted(set(self.channels) - allowed)
        if invalid:
            raise ValueError("Notification channels must be email or whatsapp.")
        return self


class ClassReminderCreateRequest(CommunicationChannelRequest):
    class_id: str
    session_date: date | None = None
    subject: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=4000)
    scheduled_for: datetime | None = None


class AnnouncementCreateRequest(CommunicationChannelRequest):
    audience: str = Field(default="all_students", max_length=32)
    class_id: str | None = None
    student_ids: list[str] = Field(default_factory=list)
    category: str = Field(default="general", max_length=80)
    subject: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=4000)
    scheduled_for: datetime | None = None

    @model_validator(mode="after")
    def validate_audience(self) -> "AnnouncementCreateRequest":
        allowed = {"all_students", "class", "students"}
        if self.audience not in allowed:
            raise ValueError("Audience must be all_students, class, or students.")
        if self.audience == "class" and not self.class_id:
            raise ValueError("Class announcements require a class.")
        if self.audience == "students" and not self.student_ids:
            raise ValueError("Student announcements require at least one student.")
        return self


class StudentPortalInviteCreateRequest(CommunicationChannelRequest):
    base_url: str = Field(default="https://www.natyarasa.co.uk", max_length=500)
    expires_in_days: int = Field(default=14, ge=1, le=90)


class RegistrationCreateRequest(BaseModel):
    student: StudentBase
    requested_program_id: str | None = None
    requested_class_id: str | None = None
    notes: str | None = Field(default=None, max_length=4000)
    source: str = Field(default="admin", min_length=1, max_length=120)
    assignments: list[StudentAssignmentCreateRequest] = Field(default_factory=list)

    @model_validator(mode="after")
    def require_registration_contact(self) -> "RegistrationCreateRequest":
        student = self.student
        has_contact = any(
            [student.contact_email, student.contact_phone, student.guardian_name]
        )
        if not has_contact:
            raise ValueError("Registration requires contact or guardian details.")
        return self


class DanceOptionSummary(BaseModel):
    id: str
    name: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ProgramSummary(BaseModel):
    id: str
    title: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ClassSummary(BaseModel):
    id: str
    name: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ProgramResponse(BaseModel):
    id: str
    title: str
    description: str | None
    level: str | None
    age_group: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    dance_options: list[DanceOptionSummary] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class DanceOptionResponse(BaseModel):
    id: str
    name: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ClassResponse(BaseModel):
    id: str
    name: str
    schedule_label: str
    day_of_week: str | None
    start_time: str | None
    end_time: str | None
    timezone: str | None
    capacity: int | None
    program_id: str | None
    dance_option_id: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    program: ProgramSummary | None = None
    dance_option: DanceOptionSummary | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentAssignmentResponse(BaseModel):
    id: str
    student_id: str
    class_id: str | None
    program_id: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    ended_at: datetime | None
    dance_class: ClassSummary | None = None
    program: ProgramSummary | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentResponse(BaseModel):
    id: str
    first_name: str | None
    last_name: str | None
    preferred_name: str | None
    contact_email: EmailStr | None
    contact_phone: str | None
    guardian_name: str | None
    notes: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None
    assignments: list[StudentAssignmentResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class TeacherResponse(BaseModel):
    id: str
    first_name: str
    last_name: str | None
    display_name: str | None
    email: EmailStr | None
    phone: str | None
    specialities: str | None
    bio: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ClassEnquiryResponse(BaseModel):
    id: str
    student_name: str
    guardian_name: str | None
    contact_email: EmailStr | None
    contact_phone: str | None
    interested_class: str | None
    student_age: str | None
    message: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GradeVideoResponse(BaseModel):
    id: str
    title: str
    grade: str
    video_url: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ConsentFormResponse(BaseModel):
    id: str
    student_id: str
    class_id: str | None
    form_type: str
    recipient_email: EmailStr | None
    recipient_phone: str | None
    delivery_methods: str
    status: str
    sent_at: datetime | None
    signed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommunicationReminderResponse(BaseModel):
    id: str
    student_id: str | None
    enquiry_id: str | None
    channel: str
    recipient: str
    subject: str
    message: str
    status: str
    scheduled_for: datetime | None
    sent_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AttendanceRecordResponse(BaseModel):
    id: str
    student_id: str
    class_id: str
    session_date: date
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime
    student: StudentResponse | None = None
    dance_class: ClassResponse | None = None

    model_config = ConfigDict(from_attributes=True)


class RegistrationRecordResponse(BaseModel):
    id: str
    student_id: str
    source: str
    student_name: str
    contact_email: EmailStr | None
    contact_phone: str | None
    guardian_name: str | None
    requested_program_id: str | None
    requested_class_id: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProgramListResponse(BaseModel):
    programs: list[ProgramResponse]


class DanceOptionListResponse(BaseModel):
    dance_options: list[DanceOptionResponse]


class ClassListResponse(BaseModel):
    classes: list[ClassResponse]


class StudentListResponse(BaseModel):
    students: list[StudentResponse]


class TeacherListResponse(BaseModel):
    teachers: list[TeacherResponse]


class ClassEnquiryListResponse(BaseModel):
    enquiries: list[ClassEnquiryResponse]


class GradeVideoListResponse(BaseModel):
    grade_videos: list[GradeVideoResponse]


class ConsentFormListResponse(BaseModel):
    consent_forms: list[ConsentFormResponse]


class CommunicationReminderListResponse(BaseModel):
    reminders: list[CommunicationReminderResponse]


class CommunicationReminderCreatedResponse(BaseModel):
    reminders: list[CommunicationReminderResponse]
    created_count: int
    skipped_count: int
    email_delivery_enabled: bool = False


class CommunicationReminderUpdateRequest(BaseModel):
    # The admin sent a WhatsApp message by hand, or decided not to send it.
    status: Literal["sent", "cancelled"]


class StudentPortalInviteCreatedResponse(BaseModel):
    invite_url: str
    expires_at: datetime
    reminders: list[CommunicationReminderResponse]
    created_count: int
    skipped_count: int


class AttendanceRecordListResponse(BaseModel):
    attendance_records: list[AttendanceRecordResponse]


class RegistrationRecordListResponse(BaseModel):
    registration_records: list[RegistrationRecordResponse]


class RegistrationCreatedResponse(BaseModel):
    student: StudentResponse
    registration_record: RegistrationRecordResponse


class SchoolOperationsSummaryResponse(BaseModel):
    active_student_count: int
    active_class_count: int
    active_program_count: int
