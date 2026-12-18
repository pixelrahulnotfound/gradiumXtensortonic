"""End-to-end tests for ListenLab."""

from __future__ import annotations

from pathlib import Path

from listenlab.config import SCENARIOS
from listenlab.evaluation import evaluate_submission, record_attempt, summarize_history
from listenlab.gradium_client import GradiumService, normalize_academic_text
from listenlab.scenarios import generate_exercise
from listenlab.ui import create_app


def test_featured_newtons_second_law_structure():
    ex = generate_exercise(
        education_level="Undergraduate",
        subject="Physics",
        scenario="Group discussion",
        topic="Newton's second law",
    )
    assert ex["title"].startswith("Newton's Second Law")
    assert ex["speakers"] == ["Aarav", "Maya"]
    assert len(ex["questions"]) == 5
    assert any(t.get("overlap") for t in ex["turns"])


def test_all_scenarios_and_hindi():
    for sc in SCENARIOS:
        ex = generate_exercise(
            education_level="Undergraduate",
            subject="Biology",
            scenario=sc,
            topic="",
        )
        assert len(ex["turns"]) >= 4
        assert len(ex["questions"]) >= 4

    ex_hi = generate_exercise(
        education_level="Undergraduate",
        subject="Physics",
        scenario="Group discussion",
        topic="Newton's second law",
        language="hi",
    )
    assert ex_hi["language"] == "hi"
    assert len(ex_hi["questions"]) == 5


def test_evaluation_and_history(tmp_path: Path):
    ex = generate_exercise()
    answers = {q["id"]: q["correct_answer"] for q in ex["questions"]}
    ev = evaluate_submission(ex, answers)
    assert ev["score"] == 5
    assert ev["score_pct"] == 100.0
    assert ev["weak_skills"] == []

    hist_file = tmp_path / "history.json"
    hist = record_attempt(ev, history_file=hist_file)
    summary = summarize_history(hist)
    assert summary["exercises_completed"] == 1
    assert summary["average_score_pct"] == 100.0


def test_normalization():
    s = normalize_academic_text("Dr. Rao measured F = ma at 4 m/s^2 with 95% confidence.")
    assert "Doctor" in s
    assert "F equals m a" in s
    assert "meters per second squared" in s
    assert "95 percent" in s


def test_gradium_synthesis_and_ui():
    svc = GradiumService()
    ex = generate_exercise()
    meta = svc.synthesize_conversation(ex["turns"], language="en", exercise_id=ex["exercise_id"])
    assert Path(meta["audio_path"]).exists()
    assert meta["duration_s"] > 10.0
    assert len(meta["turns"]) == len(ex["turns"])

    app = create_app(svc)
    assert app is not None
