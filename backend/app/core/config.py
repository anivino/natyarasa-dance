from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+pysqlite:///./natyarasa-dev.db"
    auth_cookie_name: str = "natyarasa_admin_session"
    student_auth_cookie_name: str = "natyarasa_student_session"
    auth_cookie_secure: bool = False
    auth_session_ttl_seconds: int = 60 * 60 * 8
    # Outgoing email. Cloudflare Email Service: host smtp.mx.cloudflare.net, port 465,
    # username "api_token", password an API token with "Email Sending: Edit".
    smtp_host: str | None = None
    smtp_port: int = 465
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_prefix="NATYARASA_")

    @property
    def email_enabled(self) -> bool:
        return bool(self.smtp_host and self.smtp_from)


@lru_cache
def get_settings() -> Settings:
    return Settings()
