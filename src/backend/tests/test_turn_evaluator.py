import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.services.turn_evaluator import build_turn_analysis, evaluate_turn


def test_evaluate_turn_scores_strong_relevant_answer():
    result = evaluate_turn(
        "I used Python and FastAPI to build REST APIs, added Redis caching, and improved response time by 40 percent.",
        "Python FastAPI backend APIs",
    )

    assert result["correctness"] >= 0.7
    assert result["depth"] >= 0.7
    assert result["communication"] >= 0.7


def test_evaluate_turn_marks_shallow_short_answer():
    result = evaluate_turn("Python.", "Python backend development")

    assert result["depth"] <= 0.4
    assert result["communication"] <= 0.6


def test_evaluate_turn_marks_off_topic_answer_lower_correctness():
    result = evaluate_turn(
        "I enjoy team lunches and office events more than coding tasks.",
        "database indexing and query optimization",
    )

    assert result["correctness"] <= 0.4


def test_build_turn_analysis_adds_prompt_hint_for_shallow_depth():
    analysis = {"intent": "answering", "confidence_level": "Confident"}

    result = build_turn_analysis(
        answer_text="I used Python.",
        target_topic="Python backend development",
        analysis=analysis,
    )

    assert result["turn_evaluation"]["depth"] <= 0.4
    assert "prompt_hint" in result
    assert "example" in result["prompt_hint"].lower() or "details" in result["prompt_hint"].lower()


def test_build_turn_analysis_skips_prompt_hint_when_depth_is_not_shallow():
    analysis = {"intent": "answering", "confidence_level": "Confident"}

    result = build_turn_analysis(
        answer_text="I built Python APIs with FastAPI, handled auth, and optimized SQL queries for lower latency.",
        target_topic="Python backend development",
        analysis=analysis,
    )

    assert result["turn_evaluation"]["depth"] >= 0.5
    assert "prompt_hint" not in result
