from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routers.cv import router
from app.services.interview_context import build_interview_context



def test_build_interview_context_reports_strengths_gaps_and_topics():
    result = build_interview_context(
        cv_skills=["FastAPI", "Python"],
        jd_skills=["Python", "FastAPI", "System Design"],
    )

    assert result["match_score"] < 1.0
    assert "System Design" in result["skill_gaps"]
    assert result["target_topics"]



def test_analyze_interview_context_returns_structured_cv_jd_summary():
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    response = client.post(
        "/api/cv/interview-context",
        json={
            "cv_text": "Python, FastAPI, Docker, APIs",
            "jd_text": "We need Python, FastAPI, System Design, Docker",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["interview_context"]["match_score"] == 0.75
    assert "Python" in payload["cv_skills"]
    assert "System Design" in payload["interview_context"]["skill_gaps"]
    assert payload["interview_context"]["target_topics"][0] == "System Design"
