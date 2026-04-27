import hashlib
import hmac
import secrets
from dataclasses import dataclass


PBKDF2_ALGORITHM = "pbkdf2_sha256"
PBKDF2_ITERATIONS = 600_000
SALT_BYTES = 16
TOKEN_BYTES = 32


@dataclass(frozen=True)
class IssuedSessionToken:
    raw: str
    token_hash: str


class PasswordHasher:
    def hash(self, password: str) -> str:
        salt = secrets.token_bytes(SALT_BYTES)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
        )
        return (
            f"{PBKDF2_ALGORITHM}"
            f"${PBKDF2_ITERATIONS}"
            f"${salt.hex()}"
            f"${digest.hex()}"
        )

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            algorithm, iterations, salt_hex, digest_hex = password_hash.split("$", 3)
            if algorithm != PBKDF2_ALGORITHM:
                return False
            expected = bytes.fromhex(digest_hex)
            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt_hex),
                int(iterations),
            )
            return hmac.compare_digest(actual, expected)
        except (TypeError, ValueError):
            return False


class SessionTokenGenerator:
    def issue(self) -> IssuedSessionToken:
        raw = secrets.token_urlsafe(TOKEN_BYTES)
        return IssuedSessionToken(raw=raw, token_hash=hash_session_token(raw))


def hash_session_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
