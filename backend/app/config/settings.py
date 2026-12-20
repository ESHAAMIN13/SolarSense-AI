"""Application settings, read from environment variables or the project-root .env file."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]   # .../SolarSense-AI


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")

    app_name: str = "SolarSense AI"
    app_version: str = "0.1.0"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173"   # comma separated

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "solarsense"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
