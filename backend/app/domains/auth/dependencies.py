from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.app.core.config import Settings, get_settings
from backend.app.db.session import get_db_session
from backend.app.domains.auth.errors import AuthError
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.auth.service import AuthenticationService


def auth_http_exception(error: AuthError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"error": {"code": error.code, "message": error.message}},
    )


def get_auth_service(
    session: Annotated[Session, Depends(get_db_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthenticationService:
    return AuthenticationService(
        session=session,
        session_ttl_seconds=settings.auth_session_ttl_seconds,
    )


def get_current_admin(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
    auth_service: Annotated[AuthenticationService, Depends(get_auth_service)],
) -> AdminUser:
    session_token = request.cookies.get(settings.auth_cookie_name)
    try:
        return auth_service.validate_session(session_token)
    except AuthError as error:
        raise auth_http_exception(error) from error
