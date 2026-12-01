from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db_session
from backend.app.domains.auth.dependencies import get_current_admin
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.payments.errors import PaymentError
from backend.app.domains.payments.schemas import (
    PaymentOptionCreateRequest,
    PaymentOptionListResponse,
    PaymentOptionResponse,
    PaymentOptionUpdateRequest,
    PaymentPeriodCreateRequest,
    PaymentPeriodListResponse,
    PaymentPeriodResponse,
    PaymentPeriodUpdateRequest,
    PaymentSummaryResponse,
    StudentPaymentListResponse,
    StudentPaymentResponse,
    StudentPaymentUpdateRequest,
    StudentPaymentUpsertRequest,
)
from backend.app.domains.payments.service import PaymentService


router = APIRouter(prefix="/admin/payments", tags=["payments"])


def payment_http_exception(error: PaymentError) -> HTTPException:
    return HTTPException(
        status_code=error.status_code,
        detail={"error": {"code": error.code, "message": error.message}},
    )


def get_payment_service(
    session: Annotated[Session, Depends(get_db_session)],
) -> PaymentService:
    return PaymentService(session)


CurrentAdmin = Annotated[AdminUser, Depends(get_current_admin)]
Payments = Annotated[PaymentService, Depends(get_payment_service)]


@router.get("/options", response_model=PaymentOptionListResponse)
def list_payment_options(
    current_admin: CurrentAdmin,
    service: Payments,
    active_only: bool = True,
) -> PaymentOptionListResponse:
    _ = current_admin
    return PaymentOptionListResponse(
        payment_options=service.list_payment_options(active_only=active_only)
    )


@router.post("/options", response_model=PaymentOptionResponse)
def create_payment_option(
    payload: PaymentOptionCreateRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentOptionResponse:
    _ = current_admin
    try:
        return PaymentOptionResponse.model_validate(
            service.create_payment_option(payload)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.patch("/options/{payment_option_id}", response_model=PaymentOptionResponse)
def update_payment_option(
    payment_option_id: str,
    payload: PaymentOptionUpdateRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentOptionResponse:
    _ = current_admin
    try:
        return PaymentOptionResponse.model_validate(
            service.update_payment_option(payment_option_id, payload)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.post("/options/{payment_option_id}/archive", response_model=PaymentOptionResponse)
def archive_payment_option(
    payment_option_id: str,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentOptionResponse:
    _ = current_admin
    try:
        return PaymentOptionResponse.model_validate(
            service.archive_payment_option(payment_option_id)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.get("/periods", response_model=PaymentPeriodListResponse)
def list_payment_periods(
    current_admin: CurrentAdmin,
    service: Payments,
    active_only: bool = True,
) -> PaymentPeriodListResponse:
    _ = current_admin
    return PaymentPeriodListResponse(
        payment_periods=service.list_payment_periods(active_only=active_only)
    )


@router.post("/periods", response_model=PaymentPeriodResponse)
def create_payment_period(
    payload: PaymentPeriodCreateRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentPeriodResponse:
    _ = current_admin
    try:
        return PaymentPeriodResponse.model_validate(
            service.create_payment_period(payload)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.patch("/periods/{payment_period_id}", response_model=PaymentPeriodResponse)
def update_payment_period(
    payment_period_id: str,
    payload: PaymentPeriodUpdateRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentPeriodResponse:
    _ = current_admin
    try:
        return PaymentPeriodResponse.model_validate(
            service.update_payment_period(payment_period_id, payload)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.post("/periods/{payment_period_id}/archive", response_model=PaymentPeriodResponse)
def archive_payment_period(
    payment_period_id: str,
    current_admin: CurrentAdmin,
    service: Payments,
) -> PaymentPeriodResponse:
    _ = current_admin
    try:
        return PaymentPeriodResponse.model_validate(
            service.archive_payment_period(payment_period_id)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.get("/student-payments", response_model=StudentPaymentListResponse)
def list_student_payments(
    current_admin: CurrentAdmin,
    service: Payments,
    student_id: str | None = None,
    payment_period_id: str | None = None,
) -> StudentPaymentListResponse:
    _ = current_admin
    try:
        return StudentPaymentListResponse(
            student_payments=service.list_student_payments(
                student_id=student_id,
                payment_period_id=payment_period_id,
            )
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.post("/student-payments", response_model=StudentPaymentResponse)
def upsert_student_payment(
    payload: StudentPaymentUpsertRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> StudentPaymentResponse:
    try:
        return StudentPaymentResponse.model_validate(
            service.upsert_student_payment(payload, current_admin.id)
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.patch(
    "/student-payments/{student_payment_id}",
    response_model=StudentPaymentResponse,
)
def update_student_payment(
    student_payment_id: str,
    payload: StudentPaymentUpdateRequest,
    current_admin: CurrentAdmin,
    service: Payments,
) -> StudentPaymentResponse:
    try:
        return StudentPaymentResponse.model_validate(
            service.update_student_payment(
                student_payment_id, payload, current_admin.id
            )
        )
    except PaymentError as error:
        raise payment_http_exception(error) from error


@router.get("/summary", response_model=PaymentSummaryResponse)
def get_payment_summary(
    current_admin: CurrentAdmin,
    service: Payments,
    payment_period_id: str | None = None,
) -> PaymentSummaryResponse:
    _ = current_admin
    try:
        return PaymentSummaryResponse(**service.get_summary(payment_period_id))
    except PaymentError as error:
        raise payment_http_exception(error) from error
