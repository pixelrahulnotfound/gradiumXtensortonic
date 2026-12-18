"""Deterministic answer evaluation, listening-skill diagnosis, and local practice history."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from listenlab.config import HISTORY_FILE


def _normalize_text(text: str) -> str:
    s = (text or "").strip().lower()
    s = re.sub(r"[\s.,!?;:\"'`()]+", " ", s).strip()
    return s


def _is_answer_correct(question: dict[str, Any], user_answer: str) -> bool:
    norm_user = _normalize_text(user_answer)
    if not norm_user:
        return False

    candidates = [question.get("correct_answer", "")] + list(question.get("accepted_answers", []))
    norm_candidates = [_normalize_text(c) for c in candidates if c]

    if question.get("type") == "mcq":
        return norm_user == _normalize_text(question.get("correct_answer", ""))

    # Short written answer: exact normalized match or key token/number match
    if norm_user in norm_candidates:
        return True
    for cand in norm_candidates:
        if cand and (cand in norm_user or (len(norm_user) >= 3 and norm_user in cand)):
            return True
    return False


def evaluate_submission(
    exercise: dict[str, Any],
    user_answers: dict[str, str],
    audio_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score answers, attach transcript evidence, and diagnose listening skills."""
    questions = exercise.get("questions", [])
    turns = (audio_meta or {}).get("turns") or exercise.get("turns", [])

    results: list[dict[str, Any]] = []
    skill_stats: dict[str, dict[str, int]] = {}
    correct_count = 0

    for q in questions:
        qid = q["id"]
        given = (user_answers.get(qid) or "").strip()
        is_correct = _is_answer_correct(q, given)
        if is_correct:
            correct_count += 1

        skill = q.get("skill_tag", "Detail retention")
        skill_stats.setdefault(skill, {"correct": 0, "total": 0})
        skill_stats[skill]["total"] += 1
        if is_correct:
            skill_stats[skill]["correct"] += 1

        ev_idx = q.get("evidence_turn_index", 0)
        turn_info = turns[ev_idx] if 0 <= ev_idx < len(turns) else {}
        results.append(
            {
                "id": qid,
                "question_category": q.get("question_category", ""),
                "skill_tag": skill,
                "prompt": q["prompt"],
                "user_answer": given or "(No answer provided)",
                "correct_answer": q["correct_answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
                "evidence_turn_index": ev_idx,
                "evidence_speaker": turn_info.get("speaker", ""),
                "evidence_sentence": q.get("evidence_sentence", ""),
                "evidence_start_s": turn_info.get("start_s"),
                "evidence_end_s": turn_info.get("end_s"),
                "section_audio_path": turn_info.get("section_audio_path"),
            }
        )

    total = len(questions)
    score_pct = round((correct_count / total) * 100.0, 1) if total else 0.0

    weak_skills = [
        skill
        for skill, st in skill_stats.items()
        if st["correct"] < st["total"]
    ]
    strong_skills = [
        skill
        for skill, st in skill_stats.items()
        if st["correct"] == st["total"]
    ]

    return {
        "exercise_id": exercise.get("exercise_id"),
        "title": exercise.get("title"),
        "subject": exercise.get("subject"),
        "scenario": exercise.get("scenario"),
        "education_level": exercise.get("education_level"),
        "score": correct_count,
        "total": total,
        "score_pct": score_pct,
        "results": results,
        "skill_stats": skill_stats,
        "weak_skills": weak_skills,
        "strong_skills": strong_skills,
        "note": "Performance reflects listening comprehension on this exercise only.",
    }


def load_history(history_file: Path = HISTORY_FILE) -> list[dict[str, Any]]:
    """Load local practice history entries."""
    if not history_file.exists():
        return []
    try:
        data = json.loads(history_file.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def record_attempt(evaluation: dict[str, Any], history_file: Path = HISTORY_FILE) -> list[dict[str, Any]]:
    """Append a completed exercise evaluation to local practice history."""
    history_file.parent.mkdir(parents=True, exist_ok=True)
    history = load_history(history_file)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "exercise_id": evaluation.get("exercise_id"),
        "title": evaluation.get("title"),
        "subject": evaluation.get("subject"),
        "scenario": evaluation.get("scenario"),
        "education_level": evaluation.get("education_level"),
        "score": evaluation.get("score"),
        "total": evaluation.get("total"),
        "score_pct": evaluation.get("score_pct"),
        "skill_stats": evaluation.get("skill_stats", {}),
    }
    history.append(entry)
    history_file.write_text(json.dumps(history, indent=2), encoding="utf-8")
    return history


def summarize_history(history: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute aggregate progress metrics for Home and Progress screens."""
    if not history:
        return {
            "exercises_completed": 0,
            "average_score_pct": 0.0,
            "strongest_skill": "Complete an exercise to see your strongest skill",
            "weakest_skill": "Complete an exercise to see skills to improve",
            "recent": [],
        }

    avg_pct = round(
        sum(float(h.get("score_pct", 0.0)) for h in history) / len(history), 1
    )

    agg_skills: dict[str, dict[str, int]] = {}
    for h in history:
        for skill, st in h.get("skill_stats", {}).items():
            agg_skills.setdefault(skill, {"correct": 0, "total": 0})
            agg_skills[skill]["correct"] += int(st.get("correct", 0))
            agg_skills[skill]["total"] += int(st.get("total", 0))

    if agg_skills:
        ranked = sorted(
            agg_skills.items(),
            key=lambda kv: (kv[1]["correct"] / max(1, kv[1]["total"]), kv[1]["total"]),
        )
        weakest_skill = f"{ranked[0][0]} ({round(100 * ranked[0][1]['correct'] / max(1, ranked[0][1]['total']))}%)"
        strongest_skill = f"{ranked[-1][0]} ({round(100 * ranked[-1][1]['correct'] / max(1, ranked[-1][1]['total']))}%)"
    else:
        strongest_skill = "—"
        weakest_skill = "—"

    recent = list(reversed(history[-8:]))
    return {
        "exercises_completed": len(history),
        "average_score_pct": avg_pct,
        "strongest_skill": strongest_skill,
        "weakest_skill": weakest_skill,
        "recent": recent,
    }
