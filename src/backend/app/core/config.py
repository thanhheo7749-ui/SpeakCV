# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Resolve paths:
# __file__ = <repo>/src/backend/app/core/config.py
# parents[2] = <repo>/src/backend
# parents[4] = <repo>
_THIS_FILE = Path(__file__).resolve()
_BACKEND_DIR = _THIS_FILE.parents[2]
_REPO_ROOT = _THIS_FILE.parents[4]

# Load root .env first, then allow src/backend/.env to override for local dev.
# Never override variables already injected by the OS/cloud host (Render, Docker, CI).
_root_env = _REPO_ROOT / ".env"
_backend_env = _BACKEND_DIR / ".env"
if _root_env.exists():
    load_dotenv(_root_env, override=False)
if _backend_env.exists():
    load_dotenv(_backend_env, override=False)


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _normalize_database_url(raw_url: str) -> str:
    url = (raw_url or "").strip()
    if not url:
        return "sqlite:///./speakcv.db"
    # Render / Heroku legacy postgres:// scheme
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://") :]
    if url.startswith("postgresql://") and "+psycopg" not in url:
        return "postgresql+psycopg2://" + url[len("postgresql://") :]
    return url


def _parse_origins(raw: str | None) -> List[str]:
    defaults = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    if not raw or not raw.strip():
        return defaults
    parsed = [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]
    # Always preserve explicitly configured origins
    return list(dict.fromkeys(parsed))


_WEAK_SECRETS = {
    "",
    "CHANGE-ME-IN-PRODUCTION",
    "dev-only-change-me-in-production",
    "your-random-secret-key-here",
    "secret",
}


class Settings:
    APP_VERSION: str = "2.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").strip().lower()

    # JWT & Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-change-me-in-production")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

    # CORS
    ALLOWED_ORIGINS: List[str] = _parse_origins(os.getenv("ALLOWED_ORIGINS"))

    # Database (defaults to zero-setup SQLite if DATABASE_URL is not set)
    DATABASE_URL: str = _normalize_database_url(os.getenv("DATABASE_URL", "sqlite:///./speakcv.db"))

    # AI Providers
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    OPENAI_MODEL_GPT4O_MINI: str = os.getenv("OPENAI_MODEL_GPT4O_MINI", "gpt-4o-mini").strip()
    OPENAI_MODEL_GPT4O: str = os.getenv("OPENAI_MODEL_GPT4O", "gpt-4o").strip()
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
    AI_DEMO_FALLBACK: bool = _as_bool(os.getenv("AI_DEMO_FALLBACK"), default=True)

    # Upload & Rate Limiting
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    MAX_UPLOAD_SIZE_BYTES: int = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    # Demo Mode & Admin Seed
    ENABLE_DEMO_MODE: bool = _as_bool(os.getenv("ENABLE_DEMO_MODE"), default=True)
    ENABLE_DEMO_UPGRADE: bool = _as_bool(os.getenv("ENABLE_DEMO_UPGRADE"), default=True)
    DEMO_USER_EMAIL: str = os.getenv("DEMO_USER_EMAIL", "demo@speakcv.app").strip()
    DEMO_USER_PASSWORD: str = os.getenv("DEMO_USER_PASSWORD", "Demo1234!").strip()

    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@speakcv.app").strip()
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin1234!").strip()
    ADMIN_NAME: str = os.getenv("ADMIN_NAME", "SpeakCV Admin").strip()
    RESET_ADMIN_ON_STARTUP: bool = _as_bool(os.getenv("RESET_ADMIN_ON_STARTUP"), default=False)

    # VNPay
    VNPAY_TMN_CODE: str = os.getenv("VNPAY_TMN_CODE", "").strip()
    VNPAY_HASH_SECRET: str = os.getenv("VNPAY_HASH_SECRET", "").strip()
    VNPAY_PAYMENT_URL: str = os.getenv(
        "VNPAY_PAYMENT_URL",
        "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html",
    ).strip()
    VNPAY_RETURN_URL: str = os.getenv(
        "VNPAY_RETURN_URL",
        "http://localhost:3000/upgrade/success",
    ).strip()

    def validate_for_startup(self) -> None:
        if self.ENVIRONMENT == "production" and (
            self.SECRET_KEY in _WEAK_SECRETS or len(self.SECRET_KEY) < 24
        ):
            raise RuntimeError(
                "SECRET_KEY must be set to a strong random value (>= 24 chars) when ENVIRONMENT=production."
            )

    @property
    def active_ai_provider(self) -> str:
        if self.GEMINI_API_KEY:
            return "gemini"
        if self.OPENAI_API_KEY:
            return "openai"
        if self.AI_DEMO_FALLBACK:
            return "demo"
        return "unconfigured"


settings = Settings()
