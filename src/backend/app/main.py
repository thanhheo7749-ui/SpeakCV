# Copyright (c) 2026 SpeakCV Team
# This project is licensed under the MIT License.
# See the LICENSE file in the project root for more information.

import sys
from contextlib import asynccontextmanager

# Force UTF-8 encoding for standard output to avoid UnicodeEncodeError on Windows
if hasattr(sys.stdout, "encoding") and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

# Load centralized settings FIRST so .env is populated before DB/router imports
from .core.config import settings  # noqa: E402

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from sqlalchemy import inspect, text  # noqa: E402

from .database import sql_models  # noqa: E402
from .database.database import SessionLocal, engine  # noqa: E402
from .database.seed import run_startup_seeding  # noqa: E402
from .routers import (  # noqa: E402
    admin,
    auth,
    cv,
    interview,
    jobs,
    payment,
    profile,
    questions,
    stats,
    support,
)


def ensure_profile_master_cv_column() -> None:
    inspector = inspect(engine)
    if "user_profiles" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("user_profiles")}

    with engine.begin() as connection:
        if "master_cv_text" not in columns:
            connection.execute(text("ALTER TABLE user_profiles ADD COLUMN master_cv_text TEXT NULL"))
            print("[MIGRATE] Added user_profiles.master_cv_text column")
        if "master_cv_structured" not in columns:
            if engine.dialect.name == "sqlite":
                connection.execute(text("ALTER TABLE user_profiles ADD COLUMN master_cv_structured TEXT NULL"))
            else:
                connection.execute(text("ALTER TABLE user_profiles ADD COLUMN master_cv_structured JSON NULL"))
            print("[MIGRATE] Added user_profiles.master_cv_structured column")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.validate_for_startup()
    sql_models.Base.metadata.create_all(bind=engine)
    ensure_profile_master_cv_column()
    db = SessionLocal()
    try:
        run_startup_seeding(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="SpeakCV API",
    version=settings.APP_VERSION,
    description="AI Interview Coach & ATS CV Copilot API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[
        "X-AI-Response-Text",
        "X-Interview-Trace-Id",
        "X-Interview-Analysis",
        "X-Interview-Usage",
    ],
)


@app.get("/health", tags=["Health"])
def health_check():
    db_ok = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "db": "connected" if db_ok else "error",
        "ai_provider": settings.active_ai_provider,
        "demo_mode": settings.ENABLE_DEMO_MODE,
        "demo_upgrade_enabled": settings.ENABLE_DEMO_UPGRADE,
    }


@app.get("/api/config/public", tags=["Health"])
def get_public_config():
    return {
        "version": settings.APP_VERSION,
        "ai_provider": settings.active_ai_provider,
        "demo_mode": settings.ENABLE_DEMO_MODE,
        "demo_upgrade_enabled": settings.ENABLE_DEMO_UPGRADE,
        "demo_email": settings.DEMO_USER_EMAIL if settings.ENABLE_DEMO_MODE else None,
        "demo_password": settings.DEMO_USER_PASSWORD if settings.ENABLE_DEMO_MODE else None,
        "vnpay_configured": bool(settings.VNPAY_TMN_CODE and settings.VNPAY_HASH_SECRET),
    }


app.include_router(profile.router)
app.include_router(auth.router)
app.include_router(cv.router)
app.include_router(admin.router)
app.include_router(interview.router)
app.include_router(support.router)
app.include_router(payment.router)
app.include_router(jobs.router)
app.include_router(stats.router)
app.include_router(questions.router)
