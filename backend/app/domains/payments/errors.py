from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentError(Exception):
    code: str
    message: str
    status_code: int


class PaymentRecordNotFoundError(PaymentError):
    def __init__(self, record_name: str) -> None:
        super().__init__(
            code="PAYMENT_RECORD_NOT_FOUND",
            message=f"{record_name} was not found.",
            status_code=404,
        )


class PaymentValidationError(PaymentError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code="PAYMENT_VALIDATION_ERROR",
            message=message,
            status_code=422,
        )


class PaymentArchivedReferenceError(PaymentError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code="PAYMENT_ARCHIVED_REFERENCE",
            message=message,
            status_code=409,
        )
