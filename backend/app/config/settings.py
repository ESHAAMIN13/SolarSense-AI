"""Application settings, read from environment variables or the project-root .env file."""
from functools import lru_cache
from pathlib import Path

from pydantic import model_validator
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

    jwt_secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_access_expire_minutes: int = 15
    jwt_refresh_expire_days: int = 7

    refresh_cookie_name: str = "refresh_token"

    # How many reverse proxies (for example Nginx) sit in front of the app. 0 = none, use the direct connection address.
    trusted_proxy_count: int = 0

    @property
    def cookie_secure(self) -> bool:
        """Refresh cookie is sent over HTTPS only, except in local development."""
        return self.app_env != "development"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @model_validator(mode="after")
    def _secret_must_be_real_outside_development(self):
        if self.app_env != "development" and (self.jwt_secret_key == "change-me" or len(self.jwt_secret_key) < 32):
            raise ValueError("JWT_SECRET_KEY must be a random string of at least 32 characters outside development")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
