import os
from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # Backend settings
    PROJECT_NAME: str = "Resume Audit Platform"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:3000"]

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
    AI_MODEL_NAME: str = "gpt-4-turbo-preview" # or claude-3-opus-20240229

    # File Storage Settings
    STORAGE_TYPE: Literal["local", "s3"] = "local"
    LOCAL_STORAGE_PATH: str = "storage/uploads"
    MAX_FILE_SIZE_MB: int = 10

    # Celery/Redis (optional)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

settings = Settings()