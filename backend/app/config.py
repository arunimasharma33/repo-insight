"""
Central application configuration.

All settings are read from environment variables (see .env.example at the
project root). The Mistral API key is intentionally left blank by default —
the app boots and serves the frontend fine without it, but any endpoint that
needs to call the LLM will return a clear, actionable error until the key is
set in `.env`.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Mistral -------------------------------------------------------
    MISTRAL_API_KEY: str = ""  # <-- placeholder, set this in your .env file
    MISTRAL_CHAT_MODEL: str = "mistral-large-latest"
    MISTRAL_SMALL_MODEL: str = "mistral-small-latest"
    MISTRAL_EMBED_MODEL: str = "mistral-embed"

    # --- GitHub (repo cloning) --------------------------------------------
    GITHUB_TOKEN: str = ""  # optional, raises rate limits for public repos

    # --- Auth / sessions -----------------------------------------------
    JWT_SECRET: str = "change-me-dev-secret"  # <-- set a real random value in production
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 14  # 14 days
    COOKIE_SECURE: bool = False  # set True when served over HTTPS

    # --- Email / OTP (used for signup verification + password reset) ---
    # If SMTP is left blank, OTP codes are printed to the backend console/log
    # instead of emailed, so you can still develop locally without a mail
    # provider. Fill these in (e.g. Gmail SMTP, SendGrid, Mailgun, etc.) to
    # actually send mail.
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_TLS: bool = True
    EMAIL_FROM: str = "Repo Insight AI <no-reply@repoinsight.ai>"
    OTP_EXPIRE_MINUTES: int = 10
    OTP_LENGTH: int = 6

    # --- Database (history + users) -----------------------------------
    DATABASE_URL: str = "sqlite:///./repo_insight.db"

    # --- App ---------------------------------------------------------------
    APP_ENV: str = "development"
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    BACKEND_BASE_URL: str = "http://localhost:8000"
    FRONTEND_BASE_URL: str = "http://localhost:3000"
    WORKDIR_ROOT: str = "/tmp/repo-insight-ai/repos"
    MAX_REPO_SIZE_MB: int = 300
    MAX_FILES_TO_INDEX: int = 1200
    MAX_FILE_SIZE_KB: int = 300
    CLONE_DEPTH: int = 1

    @property
    def mistral_configured(self) -> bool:
        return bool(self.MISTRAL_API_KEY and self.MISTRAL_API_KEY.strip())

    @property
    def smtp_configured(self) -> bool:
        return bool(self.SMTP_HOST and self.SMTP_USERNAME and self.SMTP_PASSWORD)


@lru_cache
def get_settings() -> Settings:
    return Settings()
