from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Book App API"
    app_version: str = "0.1.0"
    app_env: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./book_app.db"
    uploads_dir: str = "storage/uploads"
    max_upload_size_mb: int = 15
    static_uploads_url: str = "/uploads"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            origins = [item.strip() for item in value.split(",")]
            return [origin for origin in origins if origin]
        return value

    @field_validator("max_upload_size_mb")
    @classmethod
    def validate_max_upload_size_mb(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("max_upload_size_mb must be greater than 0.")
        return value

    @field_validator("static_uploads_url")
    @classmethod
    def validate_static_uploads_url(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.startswith("/"):
            raise ValueError("static_uploads_url must start with '/'.")
        return cleaned.rstrip("/") or "/uploads"


@lru_cache
def get_settings() -> Settings:
    return Settings()
