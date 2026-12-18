"""Reusable Gradium TTS, STT, voice catalog, and multi-speaker audio synthesis."""

from __future__ import annotations

import asyncio
import concurrent.futures
import hashlib
import io
import json
import os
import re
import time
from dataclasses import dataclass
from math import gcd
from pathlib import Path
from typing import Any

import gradium
import numpy as np
import requests
import soundfile as sf
from dotenv import load_dotenv
from scipy.signal import resample_poly

from listenlab.config import CACHE_DIR, GRADIUM_API_BASE

load_dotenv()

# Verified fallback voice catalog (used only if /voices/ is transiently unreachable)
FALLBACK_VOICES: dict[str, list[dict[str, str]]] = {
    "en": [
        {"uid": "3ZFJotntJMBwFIHQ", "name": "Owen", "language": "en"},
        {"uid": "4E45q0XDPBKgotfA", "name": "Laurel", "language": "en"},
        {"uid": "Tlp11Ya34Q22gf67", "name": "Nora", "language": "en"},
        {"uid": "6MFfc37kq0sBjBjy", "name": "Sterling", "language": "en"},
        {"uid": "xFGFwDSb5qLK7wGh", "name": "Elliot", "language": "en"},
    ],
    "hi": [
        {"uid": "NSjQSHQ3SOTgqC2R", "name": "Amit", "language": "hi"},
        {"uid": "iBGwpwHyGKxsGr6k", "name": "Diya", "language": "hi"},
        {"uid": "Rvx7upiOiOQ1q1mC", "name": "Siddharth", "language": "hi"},
        {"uid": "jVVCNYgum8HHwQ3e", "name": "Aditya", "language": "hi"},
    ],
}

_ABBREVIATION_REPLACEMENTS: list[tuple[str, str]] = [
    (r"\bF\s*=\s*ma\b", "F equals m a"),
    (r"\bF\s*=\s*m\s*a\b", "F equals m a"),
    (r"\bm/s\^2\b|\bm/s²\b", "meters per second squared"),
    (r"\bm/s\b", "meters per second"),
    (r"\bkm/h\b", "kilometers per hour"),
    (r"\bDr\.", "Doctor"),
    (r"\bProf\.", "Professor"),
    (r"\be\.g\.", "for example"),
    (r"\bi\.e\.", "that is"),
    (r"\bvs\.", "versus"),
    (r"\bO\(n\s*log\s*n\)", "O of n log n"),
    (r"\bO\(n\^2\)|\bO\(n²\)", "O of n squared"),
    (r"\bO\(1\)", "O of 1"),
    (r"\bO\(n\)", "O of n"),
    (r"\bCO2\b", "C O 2"),
    (r"\bH2O\b", "H 2 O"),
    (r"\bNaOH\b", "sodium hydroxide"),
    (r"\bHCl\b", "hydrochloric acid"),
    (r"\bGDP\b", "G D P"),
    (r"\bAPI\b", "A P I"),
    (r"\bpH\b", "p H"),
]


def normalize_academic_text(text: str) -> str:
    """Convert common academic notation and abbreviations into speakable text."""
    out = text
    for pattern, repl in _ABBREVIATION_REPLACEMENTS:
        out = re.sub(pattern, repl, out)
    out = re.sub(r"(\d+)\s*%", r"\1 percent", out)
    return out


def _run_coro(coro: Any) -> Any:
    """Run an async coroutine safely whether or not an event loop is active."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()


@dataclass
class UtteranceAudio:
    """Result of synthesizing a single utterance."""

    audio: np.ndarray
    sample_rate: int
    latency_ms: float
    ttfa_ms: float | None
    request_id: str | None
    cached: bool
    mode: str


class GradiumService:
    """Manages Gradium TTS, STT, voice discovery, and multi-speaker assembly."""

    def __init__(self, cache_dir: Path = CACHE_DIR) -> None:
        load_dotenv()
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._voices_cache: list[dict[str, Any]] | None = None
        self._full_duplex_info: dict[str, Any] | None = None

    def _get_api_key(self) -> str:
        key = os.environ.get("GRADIUM_API_KEY", "").strip()
        if not key:
            raise RuntimeError(
                "GRADIUM_API_KEY is not set. Add it to your environment or .env file."
            )
        return key

    def list_voices(self, language: str | None = None, refresh: bool = False) -> list[dict[str, Any]]:
        """Fetch available Gradium catalog voices, optionally filtered by language."""
        if self._voices_cache is None or refresh:
            cache_file = self.cache_dir / "voices_catalog.json"
            try:
                key = self._get_api_key()
                resp = requests.get(
                    f"{GRADIUM_API_BASE}/voices/",
                    headers={"x-api-key": key},
                    params={"include_catalog": "true"},
                    timeout=15,
                )
                resp.raise_for_status()
                self._voices_cache = resp.json()
                cache_file.write_text(json.dumps(self._voices_cache), encoding="utf-8")
            except Exception:
                if cache_file.exists():
                    self._voices_cache = json.loads(cache_file.read_text(encoding="utf-8"))
                else:
                    self._voices_cache = [
                        v for vs in FALLBACK_VOICES.values() for v in vs
                    ]

        voices = self._voices_cache or []
        if language:
            filtered = [v for v in voices if v.get("language") == language]
            if filtered:
                return filtered
        return voices

    def pick_distinct_voices(self, language: str, count: int) -> list[dict[str, Any]]:
        """Select distinct Gradium voices for a given language."""
        voices = self.list_voices(language=language)
        if not voices:
            voices = self.list_voices(language="en")
        if not voices:
            voices = FALLBACK_VOICES["en"]
        selected: list[dict[str, Any]] = []
        for i in range(count):
            selected.append(voices[i % len(voices)])
        return selected

    def probe_full_duplex(self) -> dict[str, Any]:
        """Check whether a native multi-speaker Full-Duplex TTS endpoint is available."""
        if self._full_duplex_info is not None:
            return self._full_duplex_info
        # Gradium SDK 0.6.5 exposes speech/tts (TTS), speech/asr (STT), and speech/s2s (Speech-to-Speech),
        # not a multi-turn Full-Duplex multi-speaker TTS endpoint.
        self._full_duplex_info = {
            "available": False,
            "mode": "separate-speaker-fallback",
            "reason": (
                "Installed Gradium SDK (0.6.5) provides streaming single-voice TTS (speech/tts), "
                "ASR (speech/asr), and Speech-to-Speech (speech/s2s), without a native multi-turn "
                "Full-Duplex TTS endpoint. Using sequential per-speaker Gradium TTS synthesis with "
                "controlled turn timing and overlap."
            ),
        }
        return self._full_duplex_info

    async def _tts_stream_async(
        self, text: str, voice_id: str, output_format: str = "wav"
    ) -> tuple[bytes, float, float | None, str | None]:
        self._get_api_key()
        client = gradium.GradiumClient()
        t0 = time.perf_counter()
        ttfa_ms: float | None = None
        chunks: list[bytes] = []
        stream = await client.tts_stream(
            setup={
                "model_name": "default",
                "voice_id": voice_id,
                "output_format": output_format,
            },
            text=text,
        )
        async for chunk in stream.iter_bytes():
            if ttfa_ms is None and chunk:
                ttfa_ms = (time.perf_counter() - t0) * 1000.0
            chunks.append(chunk)
        total_ms = (time.perf_counter() - t0) * 1000.0
        return b"".join(chunks), total_ms, ttfa_ms, stream.request_id

    def _tts_rest_sync(self, text: str, voice_id: str, output_format: str = "wav") -> tuple[bytes, float, str | None]:
        key = self._get_api_key()
        t0 = time.perf_counter()
        resp = requests.post(
            f"{GRADIUM_API_BASE}/post/speech/tts",
            headers={"x-api-key": key},
            json={
                "voice_id": voice_id,
                "text": text,
                "output_format": output_format,
                "only_audio": True,
            },
            timeout=45,
        )
        resp.raise_for_status()
        total_ms = (time.perf_counter() - t0) * 1000.0
        return resp.content, total_ms, resp.headers.get("X-Gradium-Session-Id")

    def synthesize_utterance(
        self,
        text: str,
        voice_id: str,
        use_streaming: bool = True,
        normalize_for_speech: bool = True,
    ) -> UtteranceAudio:
        """Synthesize a single utterance via Gradium TTS with disk caching."""
        spoken_text = normalize_academic_text(text) if normalize_for_speech else text
        digest = hashlib.sha256(f"{voice_id}|{spoken_text}|wav".encode("utf-8")).hexdigest()[:24]
        wav_path = self.cache_dir / f"utt_{digest}.wav"
        meta_path = self.cache_dir / f"utt_{digest}.json"

        if wav_path.exists() and meta_path.exists():
            audio, sr = sf.read(wav_path, dtype="float32")
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            return UtteranceAudio(
                audio=audio,
                sample_rate=sr,
                latency_ms=meta.get("latency_ms", 0.0),
                ttfa_ms=meta.get("ttfa_ms"),
                request_id=meta.get("request_id"),
                cached=True,
                mode=meta.get("mode", "streaming-tts"),
            )

        raw_bytes: bytes
        latency_ms: float
        ttfa_ms: float | None = None
        req_id: str | None = None
        mode = "streaming-tts"

        if use_streaming:
            try:
                raw_bytes, latency_ms, ttfa_ms, req_id = _run_coro(
                    self._tts_stream_async(spoken_text, voice_id, "wav")
                )
            except Exception:
                raw_bytes, latency_ms, req_id = self._tts_rest_sync(spoken_text, voice_id, "wav")
                mode = "rest-tts-fallback"
        else:
            raw_bytes, latency_ms, req_id = self._tts_rest_sync(spoken_text, voice_id, "wav")
            mode = "rest-tts"

        audio, sr = sf.read(io.BytesIO(raw_bytes), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)

        sf.write(wav_path, audio, sr)
        meta_path.write_text(
            json.dumps(
                {
                    "latency_ms": round(latency_ms, 2),
                    "ttfa_ms": round(ttfa_ms, 2) if ttfa_ms is not None else None,
                    "request_id": req_id,
                    "mode": mode,
                    "voice_id": voice_id,
                }
            ),
            encoding="utf-8",
        )
        return UtteranceAudio(
            audio=audio,
            sample_rate=sr,
            latency_ms=latency_ms,
            ttfa_ms=ttfa_ms,
            request_id=req_id,
            cached=False,
            mode=mode,
        )

    def synthesize_conversation(
        self,
        turns: list[dict[str, Any]],
        language: str = "en",
        exercise_id: str = "exercise",
    ) -> dict[str, Any]:
        """Synthesize multi-turn audio with distinct speaker voices, timing, and section clips."""
        speaker_names: list[str] = []
        for t in turns:
            sp = t["speaker"]
            if sp not in speaker_names:
                speaker_names.append(sp)

        voices = self.pick_distinct_voices(language, max(1, len(speaker_names)))
        speaker_voice_map = {
            sp: voices[idx % len(voices)] for idx, sp in enumerate(speaker_names)
        }

        turn_audios: list[tuple[dict[str, Any], UtteranceAudio]] = []
        target_sr = 48000
        for turn in turns:
            v = speaker_voice_map[turn["speaker"]]
            utt = self.synthesize_utterance(
                text=turn["text"],
                voice_id=v["uid"],
                use_streaming=True,
                normalize_for_speech=True,
            )
            target_sr = utt.sample_rate
            turn_audios.append((turn, utt))

        # Calculate timeline positions with controlled gaps and natural overlap on interruptions
        positions: list[tuple[int, int]] = []
        cursor = 0
        for idx, (turn, utt) in enumerate(turn_audios):
            if idx > 0:
                if turn.get("overlap"):
                    gap_samples = -int(0.18 * target_sr)
                else:
                    pause_s = float(turn.get("pause_before_s", 0.30))
                    gap_samples = int(pause_s * target_sr)
                cursor = max(0, cursor + gap_samples)
            start = cursor
            end = start + len(utt.audio)
            positions.append((start, end))
            cursor = end

        total_samples = max((end for _, end in positions), default=target_sr)
        mix = np.zeros(total_samples, dtype=np.float32)

        turn_metadata: list[dict[str, Any]] = []
        section_dir = self.cache_dir / f"sections_{exercise_id}"
        section_dir.mkdir(parents=True, exist_ok=True)

        for idx, ((turn, utt), (start, end)) in enumerate(zip(turn_audios, positions)):
            seg = utt.audio
            mix[start:end] += seg
            sec_path = section_dir / f"turn_{idx:02d}.wav"
            sf.write(sec_path, np.clip(seg, -1.0, 1.0), target_sr)
            v = speaker_voice_map[turn["speaker"]]
            turn_metadata.append(
                {
                    "turn_index": idx,
                    "speaker": turn["speaker"],
                    "voice_name": v.get("name", "Gradium Voice"),
                    "voice_id": v.get("uid", ""),
                    "text": turn["text"],
                    "start_s": round(start / target_sr, 2),
                    "end_s": round(end / target_sr, 2),
                    "section_audio_path": str(sec_path),
                    "overlap": bool(turn.get("overlap", False)),
                    "cached": utt.cached,
                    "latency_ms": round(utt.latency_ms, 1),
                    "ttfa_ms": round(utt.ttfa_ms, 1) if utt.ttfa_ms is not None else None,
                }
            )

        peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
        if peak > 0.98:
            mix = mix * (0.95 / peak)

        full_hash = hashlib.sha256(
            json.dumps([{"s": t["speaker"], "t": t["text"], "l": language} for t in turns]).encode()
        ).hexdigest()[:16]
        out_path = self.cache_dir / f"conv_{exercise_id}_{full_hash}.wav"
        sf.write(out_path, mix, target_sr)

        fd_info = self.probe_full_duplex()
        return {
            "audio_path": str(out_path),
            "sample_rate": target_sr,
            "duration_s": round(len(mix) / target_sr, 2),
            "speaker_voices": {
                sp: {"name": v.get("name"), "uid": v.get("uid")}
                for sp, v in speaker_voice_map.items()
            },
            "turns": turn_metadata,
            "synthesis_mode": (
                "Gradium Streaming TTS (Multi-speaker sequential assembly with controlled timing & overlap)"
                if len(speaker_names) > 1
                else "Gradium Streaming TTS (Single speaker)"
            ),
            "full_duplex_status": fd_info,
        }

    def transcribe_audio(self, audio_input: Any, language: str = "en") -> dict[str, Any]:
        """Transcribe student spoken answer using Gradium STT."""
        if audio_input is None:
            return {"text": "", "error": "No audio recorded."}

        try:
            if isinstance(audio_input, tuple) and len(audio_input) == 2:
                sr, data = audio_input
                arr = np.asarray(data)
            elif isinstance(audio_input, (str, Path)):
                arr, sr = sf.read(str(audio_input), dtype="float32")
            else:
                return {"text": "", "error": "Unsupported audio input format."}

            if arr.ndim > 1:
                arr = arr.mean(axis=1)
            if arr.dtype == np.int16:
                arr = arr.astype(np.float32) / 32768.0
            elif arr.dtype != np.float32:
                arr = arr.astype(np.float32)

            if len(arr) < int(0.2 * sr):
                return {"text": "", "error": "Recording too short. Please speak for at least 1 second."}

            if sr != 24000:
                g = gcd(24000, int(sr))
                arr = resample_poly(arr, 24000 // g, int(sr) // g)
            pcm16 = (np.clip(arr, -1.0, 1.0) * 32767.0).astype(np.int16)

            async def _stt() -> Any:
                client = gradium.GradiumClient()
                return await client.stt(
                    setup={
                        "model_name": "default",
                        "input_format": "pcm",
                        "json_config": {"language": language if language else "en"},
                    },
                    audio=pcm16,
                    sample_rate=24000,
                )

            t0 = time.perf_counter()
            res = _run_coro(_stt())
            latency_ms = (time.perf_counter() - t0) * 1000.0
            return {
                "text": (res.text or "").strip(),
                "request_id": res.request_id,
                "latency_ms": round(latency_ms, 1),
                "error": None,
            }
        except Exception as exc:
            return {"text": "", "error": f"Gradium STT error: {exc}"}
