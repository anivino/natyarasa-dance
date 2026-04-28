from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from backend.app.domains.school_operations.schemas import StudentAssignmentResponse


class StudentPortalRegisterRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    preferred_name: str | None = Field(default=None, max_length=120)
    contact_email: EmailStr
    contact_phone: str | None = Field(default=None, max_length=80)
    guardian_name: str | None = Field(default=None, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class StudentPortalLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class StudentPortalInviteClaimRequest(BaseModel):
    token: str = Field(min_length=20, max_length=300)
    password: str = Field(min_length=8, max_length=128)


class StudentPortalProfileUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    preferred_name: str | None = Field(default=None, max_length=120)
    contact_email: EmailStr | None = None
    contact_phone: str | None = Field(default=None, max_length=80)
    guardian_name: str | None = Field(default=None, max_length=200)

    @model_validator(mode="after")
    def require_at_least_one_change(self) -> "StudentPortalProfileUpdateRequest":
        if not self.model_dump(exclude_unset=True):
            raise ValueError("At least one profile field is required.")
        return self


class StudentPortalProfile(BaseModel):
    id: str
    first_name: str | None
    last_name: str | None
    preferred_name: str | None
    contact_email: EmailStr | None
    contact_phone: str | None
    guardian_name: str | None
    status: str
    portal_enabled: bool
    created_at: datetime
    updated_at: datetime
    assignments: list[StudentAssignmentResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class StudentPortalResponse(BaseModel):
    student: StudentPortalProfile


class StudentPortalPayment(BaseModel):
    id: str
    payment_period_id: str
    payment_option_id: str | None
    amount_due: Decimal | None
    amount_paid: Decimal | None
    balance_due: Decimal
    currency: str
    status: str
    paid_on: date | None
    due_date: date | None
    notes: str | None
    period_label: str | None
    period_type: str | None
    option_name: str | None


class StudentPortalPaymentsResponse(BaseModel):
    payments: list[StudentPortalPayment]
    total_due: Decimal
    total_paid: Decimal
    total_outstanding: Decimal


class StudentPortalAttendanceRecord(BaseModel):
    id: str
    class_id: str
    class_name: str | None
    session_date: date
    status: str
    notes: str | None
    term: str


class StudentPortalAttendanceResponse(BaseModel):
    attendance_records: list[StudentPortalAttendanceRecord]
    attended_count: int
    missed_count: int


class OkResponse(BaseModel):
    ok: bool = True
