from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    app_env: str = Field(default="development", validation_alias="APP_ENV")
    app_debug: bool = Field(default=False, validation_alias="APP_DEBUG")
    database_url: str = Field(default="sqlite:///./budolx.db", validation_alias="DATABASE_URL")
    # Staging flag: synthetic data mode, no external actions (blueprint §2.2)
    app_staging: bool = Field(default=False, validation_alias="APP_STAGING")
    model_provider: str = Field(default="openrouter", validation_alias="MODEL_PROVIDER")
    model_default: str = Field(default="nvidia/nemotron-3.5-lightning:free", validation_alias="MODEL_DEFAULT")
    openrouter_api_key: str = Field(default="", validation_alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(default="https://openrouter.ai/api/v1", validation_alias="OPENROUTER_BASE_URL")
    owner_email: str = Field(default="", validation_alias="OWNER_EMAIL")
    owner_password_hash: str = Field(default="", validation_alias="OWNER_PASSWORD_HASH")
    enable_memory: bool = Field(default=True, validation_alias="ENABLE_MEMORY")
    enable_approval_center: bool = Field(default=True, validation_alias="ENABLE_APPROVAL_CENTER")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()