from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=1024)


class AdminProfile(BaseModel):
    id: str
    email: EmailStr
    display_name: str

    model_config = ConfigDict(from_attributes=True)


class AdminResponse(BaseModel):
    admin: AdminProfile


class OkResponse(BaseModel):
    ok: bool = True


class ErrorPayload(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorPayload
