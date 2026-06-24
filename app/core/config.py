"""
app/core/config.py
Konfigurasi aplikasi dari file .env menggunakan pydantic-settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # ── App ───────────────────────────────────────────────────
    APP_NAME   : str  = "PadiScan API"
    APP_VERSION: str  = "2.0.0"
    APP_ENV    : str  = "development"
    HOST       : str  = "0.0.0.0"
    PORT       : int  = 8000
    DEBUG      : bool = True

    # ── Model ─────────────────────────────────────────────────
    MODEL_PATH: str = "resnet50_5class.pth"
    META_PATH : str = "model_metadata.json"

    # ── Upload ────────────────────────────────────────────────
    MAX_UPLOAD_MB: int = 10

    # ── CORS ──────────────────────────────────────────────────
    ALLOWED_ORIGINS: str = "*"

    # ── Logging ───────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE : str = "logs/padiscan.log"

    @property
    def origins_list(self) -> List[str]:
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_MB * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
