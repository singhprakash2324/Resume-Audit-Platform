import json
from typing import Annotated, Any, Literal
from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def normalize_database_url(url: str) -> str:
    """Normalize Render/Heroku postgres:// URIs for SQLAlchemy 2.0 + psycopg2."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://"):]
    return url


class Settings(BaseSettings):
    # Backend settings
    PROJECT_NAME: str = "Resume Audit Platform"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"
    BACKEND_CORS_ORIGINS: Annotated[list[str], NoDecode] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]
    BACKEND_CORS_ORIGIN_REGEX: str | None = None

    # Database settings
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "user"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "resume_audit"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str | None = None

    # AI Provider Settings
    AI_PROVIDER: Literal["openai", "anthropic"] = "openai"
    OPENAI_API_KEY: str = "sk-..."
    ANTHROPIC_API_KEY: str = "sk-ant-..."
    AI_MODEL_NAME: str = "gpt-4-turbo-preview"  # or claude-3-opus-20240229

    # File Storage Settings
    STORAGE_TYPE: Literal["local", "s3"] = "local"
    LOCAL_STORAGE_PATH: str = "storage/uploads"
    MAX_FILE_SIZE_MB: int = 10

    # Celery/Redis (optional)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                parsed = json.loads(raw)
                return [str(item).strip().rstrip("/") for item in parsed if str(item).strip()]
            return [
                item.strip().rstrip("/") if item.strip() != "*" else "*"
                for item in raw.split(",")
                if item.strip()
            ]
        if isinstance(value, list):
            return [
                str(item).strip().rstrip("/") if str(item).strip() != "*" else "*"
                for item in value
                if str(item).strip()
            ]
        return []

    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.DATABASE_URL:
            return normalize_database_url(self.DATABASE_URL.strip())
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


settings = Settings()
