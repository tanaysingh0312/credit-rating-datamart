from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables or defaults."""

    APP_NAME: str = "Credit Rating Data Mart API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    SQL_ECHO: bool = False
    AUTO_SEED_ON_STARTUP: bool = True

    DATABASE_URL: str = f"sqlite+aiosqlite:///{(BACKEND_DIR / 'data' / 'credit_rating_dm.db').as_posix()}"
    RAW_DATA_DIR: Path = BACKEND_DIR / "data" / "raw"

    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
