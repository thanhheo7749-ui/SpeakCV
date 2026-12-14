import os
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

# Ensure tests use an isolated SQLite DB (no local MySQL required)
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_speakcv_suite.db")
os.environ.setdefault("AI_DEMO_FALLBACK", "1")
os.environ.setdefault("ENABLE_DEMO_MODE", "true")
os.environ.setdefault("ENABLE_DEMO_UPGRADE", "true")

from app.core.config import Settings, settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.main import app


@pytest.fixture(scope="module")
def api_client():
    with TestClient(app) as client:
        yield client


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def test_health_and_public_config(api_client: TestClient):
    res = api_client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["db"] == "connected"
    assert "ai_provider" in body

    cfg = api_client.get("/api/config/public")
    assert cfg.status_code == 200
    assert cfg.json()["demo_mode"] is True


def test_startup_seeding_populates_demo_templates_and_questions(api_client: TestClient):
    tpl_res = api_client.get("/api/templates")
    assert tpl_res.status_code == 200
    assert len(tpl_res.json()["templates"]) >= 3

    q_res = api_client.get("/api/questions")
    assert q_res.status_code == 200
    assert len(q_res.json()["questions"]) >= 4

    # Demo candidate can log in out of the box
    token = _login(api_client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)
    profile_res = api_client.get("/api/my-profile", headers={"Authorization": f"Bearer {token}"})
    assert profile_res.status_code == 200
    assert profile_res.json()["info"]["master_cv_structured"] is not None


def test_support_rest_blocks_unauthenticated_and_idor(api_client: TestClient):
    # Unauthenticated requests rejected
    assert api_client.get("/api/support/active-chats").status_code == 401
    assert api_client.get("/api/support/messages/1").status_code == 401

    demo_token = _login(api_client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)
    admin_token = _login(api_client, settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD)

    # Regular user cannot view admin active-chats or another user's messages
    assert (
        api_client.get("/api/support/active-chats", headers={"Authorization": f"Bearer {demo_token}"}).status_code
        == 403
    )
    assert (
        api_client.get("/api/support/messages/99999", headers={"Authorization": f"Bearer {demo_token}"}).status_code
        == 403
    )

    # Admin can view active chats
    assert (
        api_client.get("/api/support/active-chats", headers={"Authorization": f"Bearer {admin_token}"}).status_code
        == 200
    )


def test_support_websocket_rejects_unauthenticated_and_non_admin(api_client: TestClient):
    # No token -> rejected
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with api_client.websocket_connect("/api/support/ws/admin"):
            pass
    assert exc_info.value.code == 4401

    # Non-admin token trying to connect as admin -> 4403
    demo_token = _login(api_client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)
    with pytest.raises(WebSocketDisconnect) as exc_info_2:
        with api_client.websocket_connect(f"/api/support/ws/admin?token={demo_token}"):
            pass
    assert exc_info_2.value.code == 4403


def test_demo_upgrade_guard_and_idempotency(api_client: TestClient, monkeypatch):
    demo_token = _login(api_client, settings.DEMO_USER_EMAIL, settings.DEMO_USER_PASSWORD)

    # When disabled, instant-upgrade must return 403
    monkeypatch.setattr(settings, "ENABLE_DEMO_UPGRADE", False)
    blocked = api_client.post(
        "/api/payment/instant-upgrade",
        headers={"Authorization": f"Bearer {demo_token}"},
    )
    assert blocked.status_code == 403

    # When enabled, credits should be idempotent (never stack unbounded += 10000)
    monkeypatch.setattr(settings, "ENABLE_DEMO_UPGRADE", True)
    r1 = api_client.post(
        "/api/payment/instant-upgrade",
        headers={"Authorization": f"Bearer {demo_token}"},
    )
    r2 = api_client.post(
        "/api/payment/instant-upgrade",
        headers={"Authorization": f"Bearer {demo_token}"},
    )
    assert r1.status_code == 200
    assert r2.status_code == 200
    assert r1.json()["credits"] == r2.json()["credits"] == 10000


def test_cors_exposes_level5_interview_headers(api_client: TestClient):
    res = api_client.options(
        "/api/chat",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert res.status_code == 200
    # Regular request with Origin exposes headers
    health_res = api_client.get("/health", headers={"Origin": "http://localhost:3000"})
    exposed = health_res.headers.get("access-control-expose-headers", "")
    for required in (
        "X-AI-Response-Text",
        "X-Interview-Trace-Id",
        "X-Interview-Analysis",
        "X-Interview-Usage",
    ):
        assert required in exposed


def test_rate_limiter_enforces_limit():
    limiter = SlidingWindowRateLimiter()
    limiter.check("bucket:user1", limit=2, window_seconds=60)
    limiter.check("bucket:user1", limit=2, window_seconds=60)
    with pytest.raises(Exception) as exc:
        limiter.check("bucket:user1", limit=2, window_seconds=60)
    assert getattr(exc.value, "status_code", None) == 429


def test_production_secret_key_validation():
    s = Settings()
    s.ENVIRONMENT = "production"
    s.SECRET_KEY = "CHANGE-ME-IN-PRODUCTION"
    with pytest.raises(RuntimeError):
        s.validate_for_startup()
