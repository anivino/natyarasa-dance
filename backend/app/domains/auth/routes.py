from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from backend.app.core.config import Settings, get_settings
from backend.app.domains.auth.dependencies import (
    auth_http_exception,
    get_auth_service,
    get_current_admin,
)
from backend.app.domains.auth.errors import AuthError
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.auth.schemas import (
    AdminProfile,
    AdminResponse,
    LoginRequest,
    OkResponse,
)
from backend.app.domains.auth.service import AuthenticationService


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=AdminResponse)
def login(
    payload: LoginRequest,
    response: Response,
    auth_service: Annotated[AuthenticationService, Depends(get_auth_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AdminResponse:
    try:
        admin_user, raw_token, expires_at = auth_service.login(
            email=payload.email,
            password=payload.password,
        )
    except AuthError as error:
        raise auth_http_exception(error) from error

    response.set_cookie(
        key=settings.auth_cookie_name,
        value=raw_token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite="lax",
        expires=expires_at,
        max_age=settings.auth_session_ttl_seconds,
    )
    return AdminResponse(admin=AdminProfile.model_validate(admin_user))


@router.post("/logout", response_model=OkResponse)
def logout(
    request: Request,
    response: Response,
    auth_service: Annotated[AuthenticationService, Depends(get_auth_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> OkResponse:
    raw_token = request.cookies.get(settings.auth_cookie_name)
    try:
        auth_service.logout(raw_token)
    except AuthError as error:
        raise auth_http_exception(error) from error

    response.delete_cookie(key=settings.auth_cookie_name)
    return OkResponse()


@router.get("/me", response_model=AdminResponse)
def me(current_admin: Annotated[AdminUser, Depends(get_current_admin)]) -> AdminResponse:
    return AdminResponse(admin=AdminProfile.model_validate(current_admin))


@router.get("/protected-check", response_model=OkResponse)
def protected_check(
    current_admin: Annotated[AdminUser, Depends(get_current_admin)],
) -> OkResponse:
    if not current_admin.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return OkResponse()
