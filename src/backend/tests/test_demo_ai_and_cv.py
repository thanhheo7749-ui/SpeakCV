import json
import os
import urllib.parse

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_speakcv_suite.db")
os.environ.setdefault("AI_DEMO_FALLBACK", "1")

from app import ai_service
from app.main import app
from app.routers import interview as interview_router


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_demo_fallback_provider_metadata(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("AI_DEMO_FALLBACK", "1")

    result = ai_service.call_ai_chat_with_meta(
        messages=[
            {"role": "system", "content": "You are an HR interviewer. Respond in natural English only."},
            {"role": "user", "content": "I built a FastAPI and Next.js platform."},
        ]
    )
    assert result["provider"] == "demo"
    assert result["content"].strip() != ""


def test_parse_master_cv_accepts_frontend_cv_text_plain_text(client: TestClient, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("AI_DEMO_FALLBACK", "1")

    res = client.post(
        "/api/cv/parse-master-cv",
        json={
            "cv_text": "Nguyen Van A\nFrontend Developer\nEmail: nva@example.com\nSkills: React, TypeScript, Next.js, Docker",
        },
    )
    assert res.status_code == 200, res.text
    cv_data = res.json()["cv_data"]
    assert cv_data["personal_info"]["email"] == "nva@example.com"
    assert "React" in cv_data["skills"]


def test_chat_preserves_ai_text_and_analysis_when_tts_fails(client: TestClient, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("AI_DEMO_FALLBACK", "1")

    class BrokenCommunicate:
        def __init__(self, *args, **kwargs):
            pass

        async def stream(self):
            raise RuntimeError("Simulated TTS network error")
            yield  # pragma: no cover

    monkeypatch.setattr(interview_router.edge_tts, "Communicate", BrokenCommunicate)

    res = client.post(
        "/api/chat",
        json={
            "user_text": "Mình có 3 năm kinh nghiệm Python FastAPI và React.",
            "jd_text": "Fullstack Engineer (Python/React)",
            "voice_id": "vi-VN-HoaiMyNeural",
            "lang": "vi",
            "mode": "general",
        },
    )
    assert res.status_code == 200
    ai_text = urllib.parse.unquote(res.headers.get("X-AI-Response-Text", ""))
    assert ai_text != ""
    assert ai_text != "Audio error."

    analysis = json.loads(urllib.parse.unquote(res.headers.get("X-Interview-Analysis", "{}")))
    usage = json.loads(urllib.parse.unquote(res.headers.get("X-Interview-Usage", "{}")))
    assert "next_topic" in analysis
    assert usage["provider"] == "demo"


def test_hint_endpoint_returns_bilingual_hints(client: TestClient, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("AI_DEMO_FALLBACK", "1")

    res_vi = client.post(
        "/api/hint",
        json={"last_question": "Hãy kể về dự án khó nhất của bạn", "jd_text": "Backend Engineer", "lang": "vi"},
    )
    assert res_vi.status_code == 200
    assert "STAR" in res_vi.json()["hint"]

    res_en = client.post(
        "/api/hint",
        json={"last_question": "Tell me about your hardest engineering problem", "jd_text": "Backend", "lang": "en"},
    )
    assert res_en.status_code == 200
    assert "Result" in res_en.json()["hint"]
