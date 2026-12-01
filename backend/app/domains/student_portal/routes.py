from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from backend.app.core.config import Settings, get_settings
from backend.app.core.rate_limit import (
    check_login_allowed,
    record_login_failure,
    record_login_success,
)
from backend.app.db.session import get_db_session
from backend.app.domains.auth.dependencies import auth_http_exception
from backend.app.domains.auth.errors import AuthError
from backend.app.domains.student_portal.schemas import (
    OkResponse,
    StudentPortalAttendanceResponse,
    StudentPortalInviteClaimRequest,
    StudentPortalLoginRequest,
    StudentPortalPaymentsResponse,
    StudentPortalProfileUpdateRequest,
    StudentPortalResponse,
)
from backend.app.domains.student_portal.service import (
    StudentChoiceRequired,
    StudentPortalError,
    StudentPortalService,
)


router = APIRouter(prefix="/student", tags=["student portal"])


def get_student_portal_service(
    session: Annotated[Session, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> StudentPortalService:
    return StudentPortalService(
        session=session,
        session_ttl_seconds=settings.auth_session_ttl_seconds,
    )


StudentPortal = Annotated[StudentPortalService, Depends(get_student_portal_service)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


def portal_http_exception(error: Exception) -> HTTPException:
    if isinstance(error, StudentChoiceRequired):
        return HTTPException(
            status_code=error.status_code,
            detail={
                "error": {
                    "code": "student_choice_required",
                    "message": error.message,
                    "students": error.students,
                }
            },
        )
    if isinstance(error, StudentPortalError):
        return HTTPException(
            status_code=error.status_code,
            detail={"error": {"code": "student_portal_error", "message": error.message}},
        )
    if isinstance(error, AuthError):
        return auth_http_exception(error)
    return HTTPException(status_code=400, detail=str(error))


def set_student_cookie(
    response: Response,
    settings: Settings,
    raw_token: str,
    expires_at,
) -> None:
    response.set_cookie(
        key=settings.student_auth_cookie_name,
        value=raw_token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite="lax",
        expires=expires_at,
        max_age=settings.auth_session_ttl_seconds,
    )


@router.post("/login", response_model=StudentPortalResponse)
def login(
    payload: StudentPortalLoginRequest,
    request: Request,
    response: Response,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalResponse:
    check_login_allowed(request, payload.email)
    try:
        student, raw_token, expires_at = service.login(
            payload.email, payload.password, payload.student_id
        )
    except AuthError as error:
        record_login_failure(request, payload.email)
        raise portal_http_exception(error) from error
    except StudentPortalError as error:
        raise portal_http_exception(error) from error
    record_login_success(payload.email)
    set_student_cookie(response, settings, raw_token, expires_at)
    return StudentPortalResponse(student=student)


@router.post("/claim", response_model=StudentPortalResponse)
def claim_invite(
    payload: StudentPortalInviteClaimRequest,
    response: Response,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalResponse:
    try:
        student, raw_token, expires_at = service.claim_invite(
            payload.token,
            payload.password,
        )
    except (AuthError, StudentPortalError) as error:
        raise portal_http_exception(error) from error
    set_student_cookie(response, settings, raw_token, expires_at)
    return StudentPortalResponse(student=student)


@router.post("/logout", response_model=OkResponse)
def logout(
    request: Request,
    response: Response,
    service: StudentPortal,
    settings: SettingsDep,
) -> OkResponse:
    try:
        service.logout(request.cookies.get(settings.student_auth_cookie_name))
    except AuthError as error:
        raise portal_http_exception(error) from error
    response.delete_cookie(key=settings.student_auth_cookie_name)
    return OkResponse()


@router.get("/me", response_model=StudentPortalResponse)
def me(
    request: Request,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalResponse:
    try:
        student = service.validate_session(
            request.cookies.get(settings.student_auth_cookie_name)
        )
    except AuthError as error:
        raise portal_http_exception(error) from error
    return StudentPortalResponse(student=student)


@router.patch("/me", response_model=StudentPortalResponse)
def update_me(
    payload: StudentPortalProfileUpdateRequest,
    request: Request,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalResponse:
    try:
        student = service.validate_session(
            request.cookies.get(settings.student_auth_cookie_name)
        )
        return StudentPortalResponse(student=service.update_profile(student, payload))
    except (AuthError, StudentPortalError) as error:
        raise portal_http_exception(error) from error


@router.get("/payments", response_model=StudentPortalPaymentsResponse)
def payments(
    request: Request,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalPaymentsResponse:
    try:
        student = service.validate_session(
            request.cookies.get(settings.student_auth_cookie_name)
        )
        payment_rows, totals = service.list_payments(student)
    except AuthError as error:
        raise portal_http_exception(error) from error
    return StudentPortalPaymentsResponse(payments=payment_rows, **totals)


@router.get("/attendance", response_model=StudentPortalAttendanceResponse)
def attendance(
    request: Request,
    service: StudentPortal,
    settings: SettingsDep,
) -> StudentPortalAttendanceResponse:
    try:
        student = service.validate_session(
            request.cookies.get(settings.student_auth_cookie_name)
        )
        attendance_rows, totals = service.list_attendance(student)
    except AuthError as error:
        raise portal_http_exception(error) from error
    return StudentPortalAttendanceResponse(
        attendance_records=attendance_rows,
        **totals,
    )
