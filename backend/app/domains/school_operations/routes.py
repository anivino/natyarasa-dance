from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from backend.app.core.config import Settings, get_settings
from backend.app.db.session import get_db_session
from backend.app.domains.auth.dependencies import get_current_admin
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.school_operations.errors import SchoolOperationsError
from backend.app.domains.school_operations.schemas import (
    AnnouncementCreateRequest,
    AttendanceRecordListResponse,
    AttendanceRecordRequest,
    AttendanceRecordResponse,
    AttendanceRecordUpdateRequest,
    ClassCreateRequest,
    ClassEnquiryCreateRequest,
    ClassEnquiryListResponse,
    ClassEnquiryResponse,
    ClassEnquiryUpdateRequest,
    ClassListResponse,
    ClassResponse,
    ClassUpdateRequest,
    ClassReminderCreateRequest,
    CommunicationReminderCreatedResponse,
    CommunicationReminderListResponse,
    CommunicationReminderResponse,
    CommunicationReminderUpdateRequest,
    ConsentFormListResponse,
    DanceOptionCreateRequest,
    DanceOptionListResponse,
    DanceOptionResponse,
    DanceOptionUpdateRequest,
    GradeVideoCreateRequest,
    GradeVideoListResponse,
    GradeVideoResponse,
    GradeVideoUpdateRequest,
    ProgramCreateRequest,
    ProgramListResponse,
    ProgramResponse,
    ProgramUpdateRequest,
    RegistrationCreatedResponse,
    RegistrationCreateRequest,
    RegistrationRecordListResponse,
    SchoolOperationsSummaryResponse,
    StudentAssignmentCreateRequest,
    StudentAssignmentResponse,
    StudentCreateRequest,
    StudentListResponse,
    StudentPortalInviteCreateRequest,
    StudentPortalInviteCreatedResponse,
    StudentResponse,
    StudentUpdateRequest,
    TeacherCreateRequest,
    TeacherListResponse,
    TeacherResponse,
    TeacherUpdateRequest,
)
from backend.app.domains.school_operations.service import SchoolOperationsService


router = APIRouter(prefix="/admin/school", tags=["school operations"])
public_router = APIRouter(prefix="/public/school", tags=["public school"])


def school_http_exception(error: SchoolOperationsError) -> HTTPException:
    return HTTPException(
        status_code=error.status_code,
        detail={"error": {"code": error.code, "message": error.message}},
    )


def get_school_operations_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> SchoolOperationsService:
    return SchoolOperationsService(session)


CurrentAdmin = Annotated[AdminUser, Depends(get_current_admin)]
SchoolService = Annotated[
    SchoolOperationsService, Depends(get_school_operations_service)
]


@public_router.post("/enquiries", response_model=ClassEnquiryResponse)
def create_public_enquiry(
    payload: ClassEnquiryCreateRequest,
    service: SchoolService,
) -> ClassEnquiryResponse:
    try:
        return ClassEnquiryResponse.model_validate(service.create_enquiry(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/programs", response_model=ProgramListResponse)
def list_programs(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> ProgramListResponse:
    _ = current_admin
    return ProgramListResponse(programs=service.list_programs(active_only=active_only))


@router.post("/programs", response_model=ProgramResponse)
def create_program(
    payload: ProgramCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ProgramResponse:
    _ = current_admin
    try:
        return ProgramResponse.model_validate(service.create_program(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/programs/{program_id}", response_model=ProgramResponse)
def update_program(
    program_id: str,
    payload: ProgramUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ProgramResponse:
    _ = current_admin
    try:
        return ProgramResponse.model_validate(service.update_program(program_id, payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/programs/{program_id}/archive", response_model=ProgramResponse)
def archive_program(
    program_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ProgramResponse:
    _ = current_admin
    try:
        return ProgramResponse.model_validate(service.archive_program(program_id))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/dance-options", response_model=DanceOptionListResponse)
def list_dance_options(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> DanceOptionListResponse:
    _ = current_admin
    return DanceOptionListResponse(
        dance_options=service.list_dance_options(active_only=active_only)
    )


@router.post("/dance-options", response_model=DanceOptionResponse)
def create_dance_option(
    payload: DanceOptionCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> DanceOptionResponse:
    _ = current_admin
    try:
        return DanceOptionResponse.model_validate(service.create_dance_option(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/dance-options/{dance_option_id}", response_model=DanceOptionResponse)
def update_dance_option(
    dance_option_id: str,
    payload: DanceOptionUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> DanceOptionResponse:
    _ = current_admin
    try:
        return DanceOptionResponse.model_validate(
            service.update_dance_option(dance_option_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/dance-options/{dance_option_id}/archive", response_model=DanceOptionResponse)
def archive_dance_option(
    dance_option_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> DanceOptionResponse:
    _ = current_admin
    try:
        return DanceOptionResponse.model_validate(
            service.archive_dance_option(dance_option_id)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/classes", response_model=ClassListResponse)
def list_classes(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> ClassListResponse:
    _ = current_admin
    return ClassListResponse(classes=service.list_classes(active_only=active_only))


@router.post("/classes", response_model=ClassResponse)
def create_class(
    payload: ClassCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ClassResponse:
    _ = current_admin
    try:
        return ClassResponse.model_validate(service.create_class(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/classes/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: str,
    payload: ClassUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ClassResponse:
    _ = current_admin
    try:
        return ClassResponse.model_validate(service.update_class(class_id, payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/classes/{class_id}/archive", response_model=ClassResponse)
def archive_class(
    class_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ClassResponse:
    _ = current_admin
    try:
        return ClassResponse.model_validate(service.archive_class(class_id))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/students", response_model=StudentListResponse)
def list_students(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> StudentListResponse:
    _ = current_admin
    return StudentListResponse(students=service.list_students(active_only=active_only))


@router.post("/students", response_model=StudentResponse)
def create_student(
    payload: StudentCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> StudentResponse:
    _ = current_admin
    try:
        return StudentResponse.model_validate(service.create_student(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: str,
    payload: StudentUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> StudentResponse:
    _ = current_admin
    try:
        return StudentResponse.model_validate(service.update_student(student_id, payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/students/{student_id}/archive", response_model=StudentResponse)
def archive_student(
    student_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> StudentResponse:
    _ = current_admin
    try:
        return StudentResponse.model_validate(service.archive_student(student_id))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post(
    "/students/{student_id}/portal-invite",
    response_model=StudentPortalInviteCreatedResponse,
)
def create_student_portal_invite(
    student_id: str,
    payload: StudentPortalInviteCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> StudentPortalInviteCreatedResponse:
    _ = current_admin
    try:
        invite_url, expires_at, reminders, skipped_count = (
            service.create_student_portal_invite(student_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return StudentPortalInviteCreatedResponse(
        invite_url=invite_url,
        expires_at=expires_at,
        reminders=reminders,
        created_count=len(reminders),
        skipped_count=skipped_count,
    )


@router.get("/attendance", response_model=AttendanceRecordListResponse)
def list_attendance_records(
    current_admin: CurrentAdmin,
    service: SchoolService,
    student_id: str | None = None,
    class_id: str | None = None,
    session_date: date | None = None,
) -> AttendanceRecordListResponse:
    _ = current_admin
    try:
        attendance_records = service.list_attendance_records(
            student_id=student_id,
            class_id=class_id,
            session_date=session_date,
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return AttendanceRecordListResponse(attendance_records=attendance_records)


@router.post("/attendance", response_model=AttendanceRecordResponse)
def record_attendance(
    payload: AttendanceRecordRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> AttendanceRecordResponse:
    _ = current_admin
    try:
        return AttendanceRecordResponse.model_validate(
            service.record_attendance(payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/attendance/{attendance_record_id}", response_model=AttendanceRecordResponse)
def update_attendance_record(
    attendance_record_id: str,
    payload: AttendanceRecordUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> AttendanceRecordResponse:
    _ = current_admin
    try:
        return AttendanceRecordResponse.model_validate(
            service.update_attendance_record(attendance_record_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/teachers", response_model=TeacherListResponse)
def list_teachers(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> TeacherListResponse:
    _ = current_admin
    return TeacherListResponse(teachers=service.list_teachers(active_only=active_only))


@router.post("/teachers", response_model=TeacherResponse)
def create_teacher(
    payload: TeacherCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> TeacherResponse:
    _ = current_admin
    try:
        return TeacherResponse.model_validate(service.create_teacher(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/teachers/{teacher_id}", response_model=TeacherResponse)
def update_teacher(
    teacher_id: str,
    payload: TeacherUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> TeacherResponse:
    _ = current_admin
    try:
        return TeacherResponse.model_validate(service.update_teacher(teacher_id, payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/teachers/{teacher_id}/archive", response_model=TeacherResponse)
def archive_teacher(
    teacher_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> TeacherResponse:
    _ = current_admin
    try:
        return TeacherResponse.model_validate(service.archive_teacher(teacher_id))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/enquiries", response_model=ClassEnquiryListResponse)
def list_enquiries(
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ClassEnquiryListResponse:
    _ = current_admin
    return ClassEnquiryListResponse(enquiries=service.list_enquiries())


@router.patch("/enquiries/{enquiry_id}", response_model=ClassEnquiryResponse)
def update_enquiry(
    enquiry_id: str,
    payload: ClassEnquiryUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ClassEnquiryResponse:
    _ = current_admin
    try:
        return ClassEnquiryResponse.model_validate(
            service.update_enquiry(enquiry_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/grade-videos", response_model=GradeVideoListResponse)
def list_grade_videos(
    current_admin: CurrentAdmin,
    service: SchoolService,
    active_only: bool = True,
) -> GradeVideoListResponse:
    _ = current_admin
    return GradeVideoListResponse(
        grade_videos=service.list_grade_videos(active_only=active_only)
    )


@router.post("/grade-videos", response_model=GradeVideoResponse)
def create_grade_video(
    payload: GradeVideoCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> GradeVideoResponse:
    _ = current_admin
    try:
        return GradeVideoResponse.model_validate(service.create_grade_video(payload))
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.patch("/grade-videos/{grade_video_id}", response_model=GradeVideoResponse)
def update_grade_video(
    grade_video_id: str,
    payload: GradeVideoUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> GradeVideoResponse:
    _ = current_admin
    try:
        return GradeVideoResponse.model_validate(
            service.update_grade_video(grade_video_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/grade-videos/{grade_video_id}/archive", response_model=GradeVideoResponse)
def archive_grade_video(
    grade_video_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> GradeVideoResponse:
    _ = current_admin
    try:
        return GradeVideoResponse.model_validate(
            service.archive_grade_video(grade_video_id)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.get("/consent-forms", response_model=ConsentFormListResponse)
def list_consent_forms(
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> ConsentFormListResponse:
    _ = current_admin
    return ConsentFormListResponse(consent_forms=service.list_consent_forms())


@router.get("/reminders", response_model=CommunicationReminderListResponse)
def list_reminders(
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> CommunicationReminderListResponse:
    _ = current_admin
    return CommunicationReminderListResponse(reminders=service.list_reminders())


@router.patch("/reminders/{reminder_id}", response_model=CommunicationReminderResponse)
def update_reminder(
    reminder_id: str,
    payload: CommunicationReminderUpdateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> CommunicationReminderResponse:
    _ = current_admin
    try:
        return CommunicationReminderResponse.model_validate(
            service.update_reminder(reminder_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/reminders/class", response_model=CommunicationReminderCreatedResponse)
def create_class_reminders(
    payload: ClassReminderCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
    settings: Annotated[Settings, Depends(get_settings)],
) -> CommunicationReminderCreatedResponse:
    _ = current_admin
    try:
        reminders, skipped_count = service.create_class_reminders(payload)
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return CommunicationReminderCreatedResponse(
        reminders=reminders,
        created_count=len(reminders),
        skipped_count=skipped_count,
        email_delivery_enabled=settings.email_enabled,
    )


@router.post(
    "/reminders/announcements",
    response_model=CommunicationReminderCreatedResponse,
)
def create_announcement(
    payload: AnnouncementCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
    settings: Annotated[Settings, Depends(get_settings)],
) -> CommunicationReminderCreatedResponse:
    _ = current_admin
    try:
        reminders, skipped_count = service.create_announcement(payload)
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return CommunicationReminderCreatedResponse(
        reminders=reminders,
        created_count=len(reminders),
        skipped_count=skipped_count,
        email_delivery_enabled=settings.email_enabled,
    )


@router.post(
    "/students/{student_id}/assignments",
    response_model=StudentAssignmentResponse,
)
def assign_student(
    student_id: str,
    payload: StudentAssignmentCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> StudentAssignmentResponse:
    _ = current_admin
    try:
        return StudentAssignmentResponse.model_validate(
            service.assign_student(student_id, payload)
        )
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error


@router.post("/registrations", response_model=RegistrationCreatedResponse)
def create_registration(
    payload: RegistrationCreateRequest,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> RegistrationCreatedResponse:
    _ = current_admin
    try:
        student, registration_record = service.create_registration(payload)
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return RegistrationCreatedResponse(
        student=StudentResponse.model_validate(student),
        registration_record=registration_record,
    )


@router.get(
    "/students/{student_id}/registrations",
    response_model=RegistrationRecordListResponse,
)
def list_registration_records(
    student_id: str,
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> RegistrationRecordListResponse:
    _ = current_admin
    try:
        registration_records = service.list_registration_records(student_id)
    except SchoolOperationsError as error:
        raise school_http_exception(error) from error
    return RegistrationRecordListResponse(registration_records=registration_records)


@router.get("/summary", response_model=SchoolOperationsSummaryResponse)
def get_summary(
    current_admin: CurrentAdmin,
    service: SchoolService,
) -> SchoolOperationsSummaryResponse:
    _ = current_admin
    return SchoolOperationsSummaryResponse(**service.get_summary())
