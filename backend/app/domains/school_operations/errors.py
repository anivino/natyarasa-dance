from dataclasses import dataclass


@dataclass(frozen=True)
class SchoolOperationsError(Exception):
    code: str
    message: str
    status_code: int


class SchoolRecordNotFoundError(SchoolOperationsError):
    def __init__(self, record_name: str) -> None:
        super().__init__(
            code="SCHOOL_RECORD_NOT_FOUND",
            message=f"{record_name} was not found.",
            status_code=404,
        )


class SchoolValidationError(SchoolOperationsError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code="SCHOOL_VALIDATION_ERROR",
            message=message,
            status_code=422,
        )


class ArchivedReferenceError(SchoolOperationsError):
    def __init__(self, message: str) -> None:
        super().__init__(
            code="SCHOOL_ARCHIVED_REFERENCE",
            message=message,
            status_code=409,
        )


class DuplicateDanceOptionError(SchoolOperationsError):
    def __init__(self) -> None:
        super().__init__(
            code="SCHOOL_DUPLICATE_DANCE_OPTION",
            message="A dance option with this name already exists.",
            status_code=409,
        )
