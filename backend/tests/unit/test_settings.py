import pytest

from app.config.settings import Settings


def test_production_rejects_default_secret():
    with pytest.raises(ValueError):
        Settings(app_env="production", jwt_secret_key="change-me", _env_file=None)


def test_production_accepts_long_secret():
    Settings(app_env="production", jwt_secret_key="x" * 40, _env_file=None)
