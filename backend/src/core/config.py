from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Variables de la App
    APP_NAME: str = "backend"
    DEBUG: bool = True  # True por defecto en dev

    # AWS DynamoDB Configuration
    TABLE_NAME: str = "OrdersTable"
    AWS_REGION: str = "us-east-1"

    # AWS Credentials (should be configured via AWS CLI or environment)
    AWS_ACCESS_KEY_ID: str | None = None
    AWS_SECRET_ACCESS_KEY: str | None = None
    AWS_SESSION_TOKEN: str | None = None

    # Configuración para leer .env
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
