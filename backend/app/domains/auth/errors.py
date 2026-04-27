from dataclasses import dataclass


@dataclass(frozen=True)
class AuthError(Exception):
    code: str
    message: str


class InvalidCredentialsError(AuthError):
    def __init__(self) -> None:
        super().__init__(
            code="AUTH_INVALID_CREDENTIALS",
            message="Invalid email or password.",
        )


class AuthRequiredError(AuthError):
    def __init__(self) -> None:
        super().__init__(
            code="AUTH_REQUIRED",
            message="Please sign in to continue.",
        )
