import os
from typing import List, Optional

# Optionally load .env
load_dotenv_flag = os.getenv("LOAD_DOTENV", "true").lower() == "true"
if load_dotenv_flag:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        # dotenv not installed or .env not present; continue using environment variables
        pass


# Try to import BaseSettings in a way that supports both pydantic v1 and v2
try:
    # pydantic v2 + pydantic-settings (preferred)
    from pydantic_settings import BaseSettings
    from pydantic import Field

    _PD_BASE = "pydantic_settings"
except Exception:
    try:
        # pydantic v1 imports
        from pydantic import BaseSettings, Field  # type: ignore

        _PD_BASE = "pydantic"
    except Exception:
        BaseSettings = None  # type: ignore
        Field = None  # type: ignore
        _PD_BASE = None

if not BaseSettings or not Field:
    raise ImportError("Either pydantic_settings or pydantic is required")


class Settings(BaseSettings):
    app_port: int = Field(8000, env="APP_PORT")
    auth_secret_key: Optional[str] = Field("AUTH_SECRET_KEY", env="AUTH_SECRET_KEY")
    database_url: Optional[str] = Field(None, env="DATABASE_URL")
    algorithm: str = Field("HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    # Refresh token lifetime in minutes (e.g. 7 days = 10080)
    refresh_token_expire_minutes: int = Field(60 * 24 * 7, env="REFRESH_TOKEN_EXPIRE_MINUTES")

    # Google OAuth
    google_client_id: Optional[str] = Field(None, env="GOOGLE_CLIENT_ID")
    google_client_secret: Optional[str] = Field(None, env="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: Optional[str] = Field(None, env="GOOGLE_REDIRECT_URI")

    # Cloudinary
    cloudinary_cloud_name: Optional[str] = Field(None, env="CLOUDINARY_CLOUD_NAME")
    cloudinary_api_key: Optional[str] = Field(None, env="CLOUDINARY_API_KEY")
    cloudinary_api_secret: Optional[str] = Field(None, env="CLOUDINARY_API_SECRET")

    # Email
    smtp_host: Optional[str] = Field(None, env="SMTP_HOST")
    smtp_port: int = Field(587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(None, env="SMTP_PASSWORD")
    smtp_from: Optional[str] = Field(None, env="SMTP_FROM")
    smtp_use_tls: bool = Field(True, env="SMTP_USE_TLS")
    sendgrid_api_key: Optional[str] = Field(None, env="SENDGRID_API_KEY")

    # Redis
    redis_host: str = Field("localhost", env="REDIS_HOST")
    redis_port: int = Field(6379, env="REDIS_PORT")
    redis_db: int = Field(0, env="REDIS_DB")
    redis_password: Optional[str] = Field(None, env="REDIS_PASSWORD")

    # Logging
    log_level: str = Field("info", env="LOG_LEVEL")
    log_file: str = Field("app.log", env="LOG_FILE")

    # CORS
    cors_origins: str = Field("cors_origins", env="CORS_ORIGINS")
    backend_cors_origins: str = Field("backend_cors_origins", env="BACKEND_CORS_ORIGINS")

    # Rate Limiting
    rate_limit: str = Field("100/hour", env="RATE_LIMIT")

    # Other Settings
    node_env: str = Field("development", env="NODE_ENV")
    debug: bool = Field(True, env="DEBUG")

    class Config:  # type: ignore
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
