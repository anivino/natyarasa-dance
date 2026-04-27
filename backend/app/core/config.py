from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+pysqlite:///./natyarasa-dev.db"
    auth_cookie_name: str = "natyarasa_admin_session"
    student_auth_cookie_name: str = "natyarasa_student_session"
    auth_cookie_secure: bool = False
    auth_session_ttl_seconds: int = 60 * 60 * 8

    model_config = SettingsConfigDict(env_file=".env", env_prefix="NATYARASA_")


@lru_cache
def get_settings() -> Settings:
    return Settings()
