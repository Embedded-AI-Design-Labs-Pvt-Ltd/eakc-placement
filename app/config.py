from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT / ".env"), extra="ignore")

    eakc_env: str = "local"
    eakc_jwt_secret: str = "change-me-local-only"
    eakc_jwt_algorithm: str = "HS256"
    eakc_access_token_minutes: int = 60
    eakc_database_url: str = f"sqlite+aiosqlite:///{(ROOT / 'data' / 'eakc_saas.db').as_posix()}"
    eakc_redis_url: str = ""
    eakc_smtp_host: str = ""
    eakc_smtp_port: int = 587
    eakc_smtp_user: str = ""
    eakc_smtp_password: str = ""
    eakc_smtp_from: str = "noreply@eakc.in"
    eakc_public_base_url: str = "http://127.0.0.1:8100"
    eakc_download_root: str = str(ROOT / "data" / "downloads")
    eakc_payment_webhook_secret: str = "local-webhook-secret"
    eakc_captcha_bypass: str = "1"
    eakc_max_login_attempts: int = 5
    eakc_lockout_minutes: int = 15
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    @property
    def razorpay_configured(self) -> bool:
        return bool(self.razorpay_key_id.strip() and self.razorpay_key_secret.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
