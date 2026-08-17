from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "TrustProof"
    database_url: str = "sqlite:///./trustproof.db"
    auth_required: bool = True
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173"
    analyst_token: str = "demo-analyst-token"
    commander_token: str = "demo-commander-token"
    auditor_token: str = "demo-auditor-token"
    admin_token: str = "demo-admin-token"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_prefix="TRUSTPROOF_",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
