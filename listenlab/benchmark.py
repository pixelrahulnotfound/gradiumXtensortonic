"""Gradium speech evaluation suite for ListenLab & TensorTonic competition findings."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from listenlab.config import DATA_DIR
from listenlab.gradium_client import GradiumService, normalize_academic_text
from listenlab.scenarios import generate_exercise

BENCHMARK_CASES: list[dict[str, str]] = [
    {
        "category": "Starter notebook hard sentence (raw)",
        "input_text": "Dr. Rao's appt is on 03/04 at 5:30 pm, fee $1,250.",
        "expected_spoken": "Doctor Rao's appointment is on March fourth at five thirty P M, fee one thousand two hundred and fifty dollars.",
        "normalize": "false",
    },
    {
        "category": "Starter notebook hard sentence (normalized)",
        "input_text": "Doctor Rao's appointment is on March fourth at five thirty P M, fee one thousand two hundred and fifty dollars.",
        "expected_spoken": "Doctor Rao's appointment is on March fourth at five thirty P M, fee one thousand two hundred and fifty dollars.",
        "normalize": "false",
    },
    {
        "category": "Subject-specific vocabulary",
        "input_text": "Phenolphthalein indicator shifts from colorless to faint pink near the stoichiometric equivalence point of hydrochloric acid and sodium hydroxide.",
        "expected_spoken": "Phenolphthalein indicator shifts from colorless to faint pink near the stoichiometric equivalence point of hydrochloric acid and sodium hydroxide.",
        "normalize": "true",
    },
    {
        "category": "Indian and international names",
        "input_text": "Professor Subramanian, Aarav Kulkarni, Doctor Francois Moreau, and Aoife O'Connor co-authored the mechanics paper.",
        "expected_spoken": "Professor Subramanian, Aarav Kulkarni, Doctor Francois Moreau, and Aoife O'Connor co-authored the mechanics paper.",
        "normalize": "true",
    },
    {
        "category": "Dates and times",
        "input_text": "The Bretton Woods session convened on July 22, 1944 at 14:15 UTC, with a follow-up review on 03/04/2026 at 5:30 pm.",
        "expected_spoken": "The Bretton Woods session convened on July twenty-second, nineteen forty-four at fourteen fifteen U T C...",
        "normalize": "true",
    },
    {
        "category": "Decimals and percentages",
        "input_text": "With 95.4% sensitivity and 22.5 milliliters of 0.10 molar titrant, the computed concentration is 0.09 molar.",
        "expected_spoken": "With ninety-five point four percent sensitivity and twenty-two point five milliliters of zero point one zero molar titrant, the computed concentration is zero point zero nine molar.",
        "normalize": "true",
    },
    {
        "category": "Mathematical expressions",
        "input_text": "By Newton's second law, F = ma, so 12 Newtons on 3 kilograms gives 4 m/s^2, while Merge Sort runs in O(n log n) time.",
        "expected_spoken": "By Newton's second law, F equals m a, so 12 Newtons on 3 kilograms gives 4 meters per second squared, while Merge Sort runs in O of n log n time.",
        "normalize": "true",
    },
    {
        "category": "Abbreviations and acronyms",
        "input_text": "Monitor pH, CO2, H2O, GDP, and API latency during the Ph.D. viva.",
        "expected_spoken": "Monitor p H, C O 2, H 2 O, G D P, and A P I latency during the Ph.D. viva.",
        "normalize": "true",
    },
    {
        "category": "Long academic sentence",
        "input_text": "Because the recursive divide step halves an input array of length n at each level of the recursion tree, there are logarithm base two of n levels in total, and merging sorted subarrays at every level requires linear work proportional to n.",
        "expected_spoken": "Full coherent reading of the multi-clause algorithmic complexity explanation without truncation or cadence breakdown.",
        "normalize": "true",
    },
]


def run_benchmarks(save_path: Path | None = None) -> dict[str, Any]:
    """Execute live Gradium TTS + STT round-trip benchmarks and multi-speaker checks."""
    svc = GradiumService()
    voices = svc.pick_distinct_voices("en", 2)
    primary_voice = voices[0]["uid"]

    rows: list[dict[str, Any]] = []
    for case in BENCHMARK_CASES:
        use_norm = case["normalize"] == "true"
        text = case["input_text"]
        spoken_input = normalize_academic_text(text) if use_norm else text
        try:
            utt = svc.synthesize_utterance(
                text=text,
                voice_id=primary_voice,
                use_streaming=True,
                normalize_for_speech=use_norm,
            )
            dur_s = round(len(utt.audio) / utt.sample_rate, 2)
            stt = svc.transcribe_audio((utt.sample_rate, utt.audio), language="en")
            rows.append(
                {
                    "category": case["category"],
                    "input_text": text,
                    "normalized_text": spoken_input,
                    "expected_spoken": case["expected_spoken"],
                    "observed_stt": stt.get("text", ""),
                    "latency_ms": round(utt.latency_ms, 1),
                    "ttfa_ms": round(utt.ttfa_ms, 1) if utt.ttfa_ms is not None else None,
                    "audio_duration_s": dur_s,
                    "request_id": utt.request_id,
                    "cached": utt.cached,
                    "status": "ok",
                }
            )
        except Exception as exc:
            rows.append(
                {
                    "category": case["category"],
                    "input_text": text,
                    "normalized_text": spoken_input,
                    "expected_spoken": case["expected_spoken"],
                    "observed_stt": "",
                    "latency_ms": None,
                    "ttfa_ms": None,
                    "audio_duration_s": None,
                    "request_id": None,
                    "cached": False,
                    "status": f"error: {exc}",
                }
            )

    # Multi-speaker + controlled overlap check using the featured Newton's 2nd law exercise
    featured = generate_exercise()
    conv = svc.synthesize_conversation(
        turns=featured["turns"],
        language="en",
        exercise_id=featured["exercise_id"],
    )

    result = {
        "single_utterance_benchmarks": rows,
        "multi_speaker_check": {
            "title": featured["title"],
            "speakers": conv["speaker_voices"],
            "total_duration_s": conv["duration_s"],
            "synthesis_mode": conv["synthesis_mode"],
            "full_duplex_status": conv["full_duplex_status"],
            "turn_count": len(conv["turns"]),
            "overlap_turns": sum(1 for t in conv["turns"] if t.get("overlap")),
        },
    }

    target = save_path or (DATA_DIR / "benchmark_results.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    out = run_benchmarks()
    print(f"Completed {len(out['single_utterance_benchmarks'])} benchmark cases.")
    for r in out["single_utterance_benchmarks"]:
        print(f"- {r['category']}: status={r['status']}, ttfa={r['ttfa_ms']}ms, lat={r['latency_ms']}ms | STT={r['observed_stt'][:75]}")
    print("Multi-speaker:", out["multi_speaker_check"]["synthesis_mode"], "| dur=", out["multi_speaker_check"]["total_duration_s"], "s")
