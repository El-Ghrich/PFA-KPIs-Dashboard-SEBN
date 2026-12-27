from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
import os
import re

load_dotenv()


class Settings(BaseSettings):
    # Environment mode: "local" (Dockerized Postgres) or "production" (Neon / Vercel Postgres)
    ENVIRONMENT: str = "production" if os.getenv("VERCEL") else "local"

    PROJECT_NAME: str = "HCM-S CIM3 KPI Dashboard"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Local Dockerized Postgres Settings
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "kpi_user"
    POSTGRES_PASSWORD: str = "SecurePassword123"
    POSTGRES_DB: str = "kpi_dashboard"
    POSTGRES_PORT: str = "5433"

    # Production Neon DB Settings
    NEON_DATABASE_URL: str | None = None
    DATABASE_URL: str | None = None

    JWT_SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() in ("production", "prod")

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        if self.is_production:
            db_url = self.DATABASE_URL or self.NEON_DATABASE_URL
            if not db_url:
                raise ValueError("ENVIRONMENT is set to 'production' but neither NEON_DATABASE_URL nor DATABASE_URL is provided.")
            url = db_url.strip().strip("'").strip('"')
            # Convert driver prefix for asyncpg (Vercel Postgres uses postgres://)
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+asyncpg://", 1)
            elif url.startswith("postgresql://"):
                url = url.replace("postgresql://", "postgresql+asyncpg://", 1)

            # Strip query params like sslmode/channel_binding because asyncpg takes ssl in connect_args
            url = re.sub(r'[&?]sslmode=[^&]*', '', url)
            url = re.sub(r'[&?]channel_binding=[^&]*', '', url)
            return url

        # Local Dockerized Postgres URI
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()