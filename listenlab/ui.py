"""Polished, warm-academic Gradio UI for ListenLab."""

from __future__ import annotations

import html
from typing import Any

import gradio as gr

from listenlab.config import (
    CACHE_DIR,
    DEFAULT_FEATURED_CONFIG,
    DIFFICULTIES,
    DURATIONS,
    EDUCATION_LEVELS,
    SCENARIO_DESCRIPTIONS,
    SCENARIOS,
    SUBJECTS,
    SUPPORTED_LANGUAGES,
)
from listenlab.evaluation import (
    evaluate_submission,
    load_history,
    record_attempt,
    summarize_history,
)
from listenlab.gradium_client import GradiumService
from listenlab.scenarios import generate_exercise

MAX_QUESTIONS = 6

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap');

body, .gradio-container {
    background-color: #FAF8F5 !important;
    color: #1E293B !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.ll-container {
    max-width: 980px !important;
    margin: 0 auto !important;
}

.ll-serif {
    font-family: 'Newsreader', Georgia, serif !important;
}

.ll-hero {
    background: #FFFFFF;
    border: 1px solid #E5E0D8;
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 16px;
}

.ll-card {
    background: #FFFFFF;
    border: 1px solid #E5E0D8;
    border-radius: 14px;
    padding: 20px 24px;
}

.ll-listening-stage {
    background: #FFFFFF;
    border: 1px solid #DFD8CC;
    border-top: 4px solid #B45309;
    border-radius: 16px;
    padding: 26px 28px;
    box-shadow: 0 4px 20px rgba(30, 41, 59, 0.05);
}

.ll-pill {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    background: #FEF3C7;
    color: #92400E;
    margin-right: 6px;
}

.ll-pill-slate {
    background: #F1F5F9;
    color: #334155;
}

.ll-hidden-notice {
    background: #FFFBEB;
    border: 1px dashed #D97706;
    border-radius: 10px;
    padding: 12px 16px;
    color: #92400E;
    font-size: 14px;
    margin-top: 12px;
}

.ll-speakers-row {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin: 14px 0;
}

.ll-speaker-badge {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 8px 14px;
}

.ll-avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    color: #FFFFFF;
    font-size: 14px;
}

.ll-modes-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 12px;
    margin-top: 12px;
}

.ll-mode-item {
    background: #FFFFFF;
    border: 1px solid #E5E0D8;
    border-radius: 12px;
    padding: 14px;
}
"""

AVATAR_COLORS = ["#B45309", "#0F766E", "#1D4ED8", "#6D28D9"]


def _render_home_modes_html() -> str:
    cards = []
    for sc in SCENARIOS:
        desc = html.escape(SCENARIO_DESCRIPTIONS.get(sc, ""))
        cards.append(
            f'<div class="ll-mode-item">'
            f'<div style="font-weight:600; color:#1E293B; margin-bottom:4px;">{html.escape(sc)}</div>'
            f'<div style="font-size:13px; color:#475569; line-height:1.45;">{desc}</div>'
            f"</div>"
        )
    return f'<div class="ll-modes-grid">{"".join(cards)}</div>'


def _render_home_history_html() -> str:
    summary = summarize_history(load_history())
    if summary["exercises_completed"] == 0:
        return (
            '<div class="ll-card" style="margin-top:12px;">'
            '<div style="font-weight:600; margin-bottom:4px;">Recent Practice</div>'
            '<div style="color:#64748B; font-size:14px;">No exercises completed yet. Try the featured Physics discussion or configure your own session.</div>'
            "</div>"
        )
    rows = []
    for item in summary["recent"][:3]:
        rows.append(
            f'<div style="display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px solid #F1F5F9; font-size:14px;">'
            f'<span><strong>{html.escape(str(item.get("subject", "")))}</strong> · {html.escape(str(item.get("scenario", "")))} — {html.escape(str(item.get("title", "")))}</span>'
            f'<span style="font-weight:600; color:#B45309;">{item.get("score")}/{item.get("total")} ({item.get("score_pct")}%)</span>'
            f"</div>"
        )
    return (
        '<div class="ll-card" style="margin-top:12px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">'
        f'<span style="font-weight:600;">Recent Practice</span>'
        f'<span style="font-size:13px; color:#475569;">Completed: {summary["exercises_completed"]} · Avg: {summary["average_score_pct"]}%</span>'
        f"</div>"
        f'{"".join(rows)}'
        "</div>"
    )


def _render_listening_header_html(exercise: dict[str, Any], audio_meta: dict[str, Any]) -> str:
    title = html.escape(exercise.get("title", ""))
    level = html.escape(exercise.get("education_level", ""))
    subject = html.escape(exercise.get("subject", ""))
    scenario = html.escape(exercise.get("scenario", ""))
    diff = html.escape(exercise.get("difficulty", ""))
    obj = html.escape(exercise.get("learning_objective", ""))
    duration_s = audio_meta.get("duration_s", 0)
    synth_mode = html.escape(audio_meta.get("synthesis_mode", "Gradium TTS"))

    speaker_badges = []
    speaker_voices = audio_meta.get("speaker_voices", {})
    for idx, sp in enumerate(exercise.get("speakers", [])):
        vname = html.escape(str((speaker_voices.get(sp) or {}).get("name", "Gradium Voice")))
        color = AVATAR_COLORS[idx % len(AVATAR_COLORS)]
        initial = html.escape(sp[0].upper()) if sp else "S"
        speaker_badges.append(
            f'<div class="ll-speaker-badge">'
            f'<div class="ll-avatar" style="background:{color};">{initial}</div>'
            f'<div><div style="font-weight:600; font-size:14px;">{html.escape(sp)}</div>'
            f'<div style="font-size:12px; color:#64748B;">Gradium Voice: {vname}</div></div>'
            f"</div>"
        )

    return (
        f'<div>'
        f'<div style="margin-bottom:10px;">'
        f'<span class="ll-pill">{level}</span>'
        f'<span class="ll-pill ll-pill-slate">{subject}</span>'
        f'<span class="ll-pill ll-pill-slate">{scenario}</span>'
        f'<span class="ll-pill ll-pill-slate">{diff} · {duration_s}s</span>'
        f"</div>"
        f'<h2 class="ll-serif" style="margin:6px 0 6px 0; font-size:26px;">{title}</h2>'
        f'<p style="color:#475569; font-size:14px; margin:0 0 10px 0;"><strong>Learning objective:</strong> {obj}</p>'
        f'<div class="ll-speakers-row">{"".join(speaker_badges)}</div>'
        f'<div style="font-size:12px; color:#64748B;">Audio engine: {synth_mode}</div>'
        f'<div class="ll-hidden-notice">'
        f'<strong>Transcript hidden:</strong> Listen carefully without reading. The full transcript and timestamped evidence will unlock after you submit your answers.'
        f"</div>"
        f"</div>"
    )


def _render_progress_html() -> tuple[str, list[list[Any]]]:
    summary = summarize_history(load_history())
    cards_html = (
        '<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px,1fr)); gap:12px; margin-bottom:16px;">'
        f'<div class="ll-card"><div style="font-size:12px; color:#64748B;">EXERCISES COMPLETED</div><div style="font-size:28px; font-weight:700; color:#1E293B;">{summary["exercises_completed"]}</div></div>'
        f'<div class="ll-card"><div style="font-size:12px; color:#64748B;">AVERAGE SCORE</div><div style="font-size:28px; font-weight:700; color:#B45309;">{summary["average_score_pct"]}%</div></div>'
        f'<div class="ll-card"><div style="font-size:12px; color:#64748B;">STRONGEST SKILL</div><div style="font-size:15px; font-weight:600; color:#0F766E; margin-top:6px;">{html.escape(str(summary["strongest_skill"]))}</div></div>'
        f'<div class="ll-card"><div style="font-size:12px; color:#64748B;">FOCUS AREA</div><div style="font-size:15px; font-weight:600; color:#B91C1C; margin-top:6px;">{html.escape(str(summary["weakest_skill"]))}</div></div>'
        "</div>"
    )
    table_rows = [
        [
            h.get("timestamp", "")[:10],
            h.get("education_level", ""),
            h.get("subject", ""),
            h.get("scenario", ""),
            h.get("title", ""),
            f"{h.get('score')}/{h.get('total')} ({h.get('score_pct')}%)",
        ]
        for h in summary["recent"]
    ]
    return cards_html, table_rows


def _render_feedback_html(evaluation: dict[str, Any], audio_meta: dict[str, Any]) -> tuple[str, str]:
    score = evaluation["score"]
    total = evaluation["total"]
    pct = evaluation["score_pct"]
    weak = evaluation.get("weak_skills", [])
    strong = evaluation.get("strong_skills", [])

    weak_html = ", ".join(html.escape(s) for s in weak) if weak else "None on this exercise"
    strong_html = ", ".join(html.escape(s) for s in strong) if strong else "Keep practising to build strengths"

    summary_html = (
        f'<div class="ll-card" style="border-top:4px solid #0F766E; margin-bottom:16px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">'
        f'<div><h2 class="ll-serif" style="margin:0;">Score: {score} / {total} ({pct}%)</h2>'
        f'<div style="font-size:13px; color:#64748B; margin-top:4px;">{html.escape(evaluation.get("note", ""))}</div></div>'
        f'<div style="text-align:right; font-size:13px;">'
        f'<div><strong style="color:#0F766E;">Strong skills:</strong> {strong_html}</div>'
        f'<div><strong style="color:#B91C1C;">Skills to improve:</strong> {weak_html}</div>'
        f"</div></div></div>"
    )

    turns = audio_meta.get("turns", [])
    transcript_lines = []
    for t in turns:
        sp = html.escape(t.get("speaker", "Speaker"))
        st = t.get("start_s", 0.0)
        en = t.get("end_s", 0.0)
        txt = html.escape(t.get("text", ""))
        transcript_lines.append(
            f'<div style="padding:8px 10px; border-bottom:1px solid #F1F5F9;">'
            f'<span style="font-size:12px; color:#64748B; font-family:monospace;">[{st:.1f}s–{en:.1f}s]</span> '
            f'<strong style="color:#1E293B;">{sp}:</strong> '
            f'<span style="color:#334155;">{txt}</span>'
            f"</div>"
        )
    transcript_html = (
        '<div class="ll-card">'
        '<h3 class="ll-serif" style="margin-top:0;">Revealed Transcript</h3>'
        f'{"".join(transcript_lines)}'
        "</div>"
    )
    return summary_html, transcript_html


def create_app(service: GradiumService | None = None) -> gr.Blocks:
    """Create the ListenLab Gradio Blocks application."""
    svc = service or GradiumService()
    lang_choices = [(f"{name} ({code})", code) for code, name in SUPPORTED_LANGUAGES.items()]

    with gr.Blocks(title="ListenLab — Academic Listening Gym") as demo:
        state_exercise = gr.State(None)
        state_audio_meta = gr.State(None)

        with gr.Column(elem_classes=["ll-container"]):
            # Top Bar
            with gr.Row():
                gr.Markdown(
                    "### ListenLab — Academic Listening Gym\n"
                    "*Listen → Understand → Answer → Replay → Improve*"
                )
                with gr.Row():
                    nav_home = gr.Button("Home", size="sm")
                    nav_config = gr.Button("Configure", size="sm")
                    nav_progress = gr.Button("Progress", size="sm")

            # SCREEN A: HOME
            with gr.Column(visible=True) as view_home:
                gr.HTML(
                    '<div class="ll-hero">'
                    '<div class="ll-pill">Gradium Voice Challenge · Academic Listening</div>'
                    '<h1 class="ll-serif" style="font-size:34px; margin:10px 0 8px 0;">Train your ear for real academic speech.</h1>'
                    '<p style="font-size:16px; color:#475569; max-width:720px; line-height:1.55; margin:0;">'
                    'Practise understanding university lectures, multi-speaker debates, lab procedures, viva examinations, '
                    'and group project meetings—without seeing the transcript until you finish.'
                    "</p>"
                    "</div>"
                )
                with gr.Row():
                    btn_start_practising = gr.Button(
                        "Start Practising →", variant="primary", size="lg"
                    )
                    btn_featured_demo = gr.Button(
                        "Try Featured Demo (Physics: Newton's 2nd Law)",
                        variant="secondary",
                        size="lg",
                    )
                home_status = gr.Markdown("")
                gr.HTML("<h4>Practice Modes</h4>" + _render_home_modes_html())
                home_history_html = gr.HTML(_render_home_history_html())

            # SCREEN B: PRACTICE CONFIGURATION
            with gr.Column(visible=False) as view_config:
                gr.Markdown("## Configure Your Listening Exercise")
                with gr.Row():
                    cfg_level = gr.Dropdown(
                        label="Education Level",
                        choices=EDUCATION_LEVELS,
                        value=DEFAULT_FEATURED_CONFIG["education_level"],
                    )
                    cfg_subject = gr.Dropdown(
                        label="Subject",
                        choices=SUBJECTS,
                        value=DEFAULT_FEATURED_CONFIG["subject"],
                    )
                    cfg_scenario = gr.Dropdown(
                        label="Listening Scenario",
                        choices=SCENARIOS,
                        value=DEFAULT_FEATURED_CONFIG["scenario"],
                    )
                with gr.Row():
                    cfg_topic = gr.Textbox(
                        label="Topic (or Custom Topic)",
                        value=DEFAULT_FEATURED_CONFIG["topic"],
                        placeholder="e.g., Newton's second law",
                    )
                    cfg_difficulty = gr.Dropdown(
                        label="Difficulty",
                        choices=DIFFICULTIES,
                        value=DEFAULT_FEATURED_CONFIG["difficulty"],
                    )
                    cfg_duration = gr.Dropdown(
                        label="Target Duration",
                        choices=list(DURATIONS.keys()),
                        value=DEFAULT_FEATURED_CONFIG["duration"],
                    )
                    cfg_language = gr.Dropdown(
                        label="Language (Gradium Supported)",
                        choices=lang_choices,
                        value=DEFAULT_FEATURED_CONFIG["language"],
                    )

                with gr.Row():
                    preset_physics = gr.Button("Preset: Physics Discussion (Default)", size="sm")
                    preset_lab = gr.Button("Preset: Chemistry Lab (Titration)", size="sm")
                    preset_lecture = gr.Button("Preset: CS Lecture (Merge Sort)", size="sm")

                btn_generate = gr.Button("Generate Audio Exercise", variant="primary", size="lg")
                cfg_status = gr.Markdown("")

            # SCREEN D: LISTENING SCREEN (Visual Center)
            with gr.Column(visible=False) as view_listen:
                with gr.Column(elem_classes=["ll-listening-stage"]):
                    listen_header_html = gr.HTML("")
                    listen_audio = gr.Audio(
                        label="Academic Audio Player",
                        type="filepath",
                        interactive=False,
                        waveform_options={
                            "waveform_color": "#CBD5E1",
                            "waveform_progress_color": "#B45309",
                        },
                    )
                    with gr.Row():
                        btn_to_questions = gr.Button(
                            "I'm Ready — Answer Questions →", variant="primary", size="lg"
                        )
                        btn_retry_listen = gr.Button("Regenerate / Retry", variant="secondary")
                        btn_back_config = gr.Button("Change Topic")
                    listen_status = gr.Markdown("")

            # SCREEN E: COMPREHENSION CHALLENGE
            with gr.Column(visible=False) as view_questions:
                gr.Markdown(
                    "## Comprehension Challenge\n"
                    "Answer based on what you heard. For short written answers, you may type or use **Speak Your Answer (Gradium STT)**."
                )
                q_groups = []
                q_prompts = []
                q_radios = []
                q_texts = []
                stt_rows = []
                stt_mics = []
                stt_btns = []
                stt_statuses = []

                for i in range(MAX_QUESTIONS):
                    with gr.Column(visible=False, elem_classes=["ll-card"]) as qg:
                        qp = gr.Markdown("")
                        qr = gr.Radio(label="Select one answer", choices=[], visible=False)
                        qt = gr.Textbox(
                            label="Your short answer",
                            placeholder="Type your answer here...",
                            visible=False,
                        )
                        with gr.Row(visible=False) as sr:
                            mic = gr.Audio(
                                sources=["microphone"],
                                type="numpy",
                                label="Optional: Speak Your Answer (Gradium STT)",
                            )
                            sbtn = gr.Button("Transcribe Spoken Answer", size="sm")
                            sst = gr.Markdown("")
                    q_groups.append(qg)
                    q_prompts.append(qp)
                    q_radios.append(qr)
                    q_texts.append(qt)
                    stt_rows.append(sr)
                    stt_mics.append(mic)
                    stt_btns.append(sbtn)
                    stt_statuses.append(sst)

                with gr.Row():
                    btn_submit_answers = gr.Button("Submit Answers", variant="primary", size="lg")
                    btn_relisten_before_submit = gr.Button("← Back to Audio")

            # SCREEN F: FEEDBACK
            with gr.Column(visible=False) as view_feedback:
                gr.Markdown("## Listening Feedback & Evidence")
                fb_summary_html = gr.HTML("")
                fb_replay_full = gr.Audio(
                    label="Replay Full Exercise Audio",
                    type="filepath",
                    interactive=False,
                )
                fb_item_groups = []
                fb_item_mds = []
                fb_item_audios = []
                for i in range(MAX_QUESTIONS):
                    with gr.Column(visible=False, elem_classes=["ll-card"]) as fbg:
                        fbm = gr.Markdown("")
                        fba = gr.Audio(
                            label="Replay Supporting Section",
                            type="filepath",
                            interactive=False,
                        )
                    fb_item_groups.append(fbg)
                    fb_item_mds.append(fbm)
                    fb_item_audios.append(fba)

                fb_transcript_html = gr.HTML("")
                with gr.Row():
                    btn_another_exercise = gr.Button("Start Another Exercise", variant="primary")
                    btn_view_progress_from_fb = gr.Button("View Progress")

            # SCREEN G: PROGRESS
            with gr.Column(visible=False) as view_progress:
                gr.Markdown("## Your Listening Progress")
                prog_cards_html = gr.HTML("")
                prog_table = gr.Dataframe(
                    headers=["Date", "Level", "Subject", "Scenario", "Topic", "Score"],
                    interactive=False,
                )
                btn_prog_start = gr.Button("Start New Exercise", variant="primary")

        # Helper to switch visible screen
        def _show_screen(target: str):
            return (
                gr.update(visible=(target == "home")),
                gr.update(visible=(target == "config")),
                gr.update(visible=(target == "listen")),
                gr.update(visible=(target == "questions")),
                gr.update(visible=(target == "feedback")),
                gr.update(visible=(target == "progress")),
            )

        all_views = [view_home, view_config, view_listen, view_questions, view_feedback, view_progress]

        def go_home():
            return (*_show_screen("home"), _render_home_history_html())

        def go_config():
            return _show_screen("config")

        def go_progress():
            cards, rows = _render_progress_html()
            return (*_show_screen("progress"), cards, rows)

        nav_home.click(go_home, outputs=[*all_views, home_history_html])
        nav_config.click(go_config, outputs=all_views)
        btn_start_practising.click(go_config, outputs=all_views)
        btn_back_config.click(go_config, outputs=all_views)
        btn_another_exercise.click(go_config, outputs=all_views)
        btn_prog_start.click(go_config, outputs=all_views)
        nav_progress.click(go_progress, outputs=[*all_views, prog_cards_html, prog_table])
        btn_view_progress_from_fb.click(go_progress, outputs=[*all_views, prog_cards_html, prog_table])

        # Presets
        preset_physics.click(
            lambda: ("Undergraduate", "Physics", "Group discussion", "Newton's second law", "Intermediate", "Medium (60-90s)", "en"),
            outputs=[cfg_level, cfg_subject, cfg_scenario, cfg_topic, cfg_difficulty, cfg_duration, cfg_language],
        )
        preset_lab.click(
            lambda: ("Undergraduate", "Chemistry", "Laboratory", "Acid-base titration", "Intermediate", "Medium (60-90s)", "en"),
            outputs=[cfg_level, cfg_subject, cfg_scenario, cfg_topic, cfg_difficulty, cfg_duration, cfg_language],
        )
        preset_lecture.click(
            lambda: ("Undergraduate", "Computer Science", "Lecture", "Merge Sort and divide-and-conquer", "Intermediate", "Medium (60-90s)", "en"),
            outputs=[cfg_level, cfg_subject, cfg_scenario, cfg_topic, cfg_difficulty, cfg_duration, cfg_language],
        )

        def _build_and_open_listening(level, subject, scenario, topic, difficulty, duration, language):
            try:
                ex = generate_exercise(
                    education_level=level,
                    subject=subject,
                    scenario=scenario,
                    topic=topic,
                    difficulty=difficulty,
                    duration=duration,
                    language=language,
                )
                audio_meta = svc.synthesize_conversation(
                    turns=ex["turns"],
                    language=language,
                    exercise_id=ex["exercise_id"],
                )
                header = _render_listening_header_html(ex, audio_meta)
                return (
                    ex,
                    audio_meta,
                    header,
                    audio_meta["audio_path"],
                    "",
                    "",
                    *_show_screen("listen"),
                )
            except Exception as exc:
                err = f"**Error generating exercise:** {exc}"
                return (
                    None,
                    None,
                    "",
                    None,
                    err,
                    err,
                    *_show_screen("config"),
                )

        btn_generate.click(
            _build_and_open_listening,
            inputs=[cfg_level, cfg_subject, cfg_scenario, cfg_topic, cfg_difficulty, cfg_duration, cfg_language],
            outputs=[state_exercise, state_audio_meta, listen_header_html, listen_audio, cfg_status, listen_status, *all_views],
        )

        def _run_featured_demo():
            return _build_and_open_listening(
                DEFAULT_FEATURED_CONFIG["education_level"],
                DEFAULT_FEATURED_CONFIG["subject"],
                DEFAULT_FEATURED_CONFIG["scenario"],
                DEFAULT_FEATURED_CONFIG["topic"],
                DEFAULT_FEATURED_CONFIG["difficulty"],
                DEFAULT_FEATURED_CONFIG["duration"],
                DEFAULT_FEATURED_CONFIG["language"],
            )

        btn_featured_demo.click(
            _run_featured_demo,
            outputs=[state_exercise, state_audio_meta, listen_header_html, listen_audio, home_status, listen_status, *all_views],
        )

        def _retry_current(ex, level, subject, scenario, topic, difficulty, duration, language):
            if ex:
                return _build_and_open_listening(
                    ex["education_level"],
                    ex["subject"],
                    ex["scenario"],
                    ex["topic"],
                    ex["difficulty"],
                    ex["duration_label"],
                    ex["language"],
                )
            return _build_and_open_listening(level, subject, scenario, topic, difficulty, duration, language)

        btn_retry_listen.click(
            _retry_current,
            inputs=[state_exercise, cfg_level, cfg_subject, cfg_scenario, cfg_topic, cfg_difficulty, cfg_duration, cfg_language],
            outputs=[state_exercise, state_audio_meta, listen_header_html, listen_audio, cfg_status, listen_status, *all_views],
        )

        def _open_questions(ex):
            if not ex:
                return (*_show_screen("config"), *([gr.update()] * (MAX_QUESTIONS * 4)))
            qs = ex.get("questions", [])
            updates_g, updates_p, updates_r, updates_t, updates_sr = [], [], [], [], []
            for i in range(MAX_QUESTIONS):
                if i < len(qs):
                    q = qs[i]
                    is_mcq = q.get("type") == "mcq"
                    updates_g.append(gr.update(visible=True))
                    updates_p.append(f"**Q{i + 1} ({q.get('question_category', '')})**: {q['prompt']}")
                    updates_r.append(gr.update(visible=is_mcq, choices=q.get("options", []), value=None))
                    updates_t.append(gr.update(visible=not is_mcq, value=""))
                    updates_sr.append(gr.update(visible=not is_mcq))
                else:
                    updates_g.append(gr.update(visible=False))
                    updates_p.append("")
                    updates_r.append(gr.update(visible=False, choices=[], value=None))
                    updates_t.append(gr.update(visible=False, value=""))
                    updates_sr.append(gr.update(visible=False))
            return (*_show_screen("questions"), *updates_g, *updates_p, *updates_r, *updates_t, *updates_sr)

        btn_to_questions.click(
            _open_questions,
            inputs=[state_exercise],
            outputs=[*all_views, *q_groups, *q_prompts, *q_radios, *q_texts, *stt_rows],
        )
        btn_relisten_before_submit.click(lambda: _show_screen("listen"), outputs=all_views)

        # STT transcription wiring per short-answer slot
        for idx in range(MAX_QUESTIONS):
            def _make_stt_handler():
                def _transcribe(audio_in, ex):
                    lang = (ex or {}).get("language", "en")
                    res = svc.transcribe_audio(audio_in, language=lang)
                    if res.get("error"):
                        return gr.update(), f"*{res['error']}*"
                    return res["text"], f"*Transcribed via Gradium STT ({res.get('latency_ms')} ms)*"
                return _transcribe

            stt_btns[idx].click(
                _make_stt_handler(),
                inputs=[stt_mics[idx], state_exercise],
                outputs=[q_texts[idx], stt_statuses[idx]],
            )

        def _submit_answers(ex, audio_meta, *answers_flat):
            if not ex:
                return (*_show_screen("config"), "", None, "", *([gr.update()] * (MAX_QUESTIONS * 3)))
            radios = answers_flat[:MAX_QUESTIONS]
            texts = answers_flat[MAX_QUESTIONS:]
            qs = ex.get("questions", [])
            user_answers: dict[str, str] = {}
            for i, q in enumerate(qs):
                user_answers[q["id"]] = (radios[i] if q.get("type") == "mcq" else texts[i]) or ""

            evaluation = evaluate_submission(ex, user_answers, audio_meta)
            record_attempt(evaluation)
            summary_html, transcript_html = _render_feedback_html(evaluation, audio_meta or {})

            fbg_u, fbm_u, fba_u = [], [], []
            res_list = evaluation["results"]
            for i in range(MAX_QUESTIONS):
                if i < len(res_list):
                    r = res_list[i]
                    badge = "Correct" if r["is_correct"] else "Incorrect"
                    md = (
                        f"### Q{i + 1} · {badge} ({r['question_category']})\n"
                        f"**Question:** {r['prompt']}\n\n"
                        f"- **Your answer:** {r['user_answer']}\n"
                        f"- **Correct answer:** {r['correct_answer']}\n"
                        f"- **Explanation:** {r['explanation']}\n"
                        f"- **Transcript evidence ({r['evidence_speaker']} · {r['evidence_start_s']}s–{r['evidence_end_s']}s):** "
                        f"\"{r['evidence_sentence']}\""
                    )
                    fbg_u.append(gr.update(visible=True))
                    fbm_u.append(md)
                    fba_u.append(r.get("section_audio_path"))
                else:
                    fbg_u.append(gr.update(visible=False))
                    fbm_u.append("")
                    fba_u.append(None)

            return (
                *_show_screen("feedback"),
                summary_html,
                (audio_meta or {}).get("audio_path"),
                transcript_html,
                *fbg_u,
                *fbm_u,
                *fba_u,
            )

        btn_submit_answers.click(
            _submit_answers,
            inputs=[state_exercise, state_audio_meta, *q_radios, *q_texts],
            outputs=[
                *all_views,
                fb_summary_html,
                fb_replay_full,
                fb_transcript_html,
                *fb_item_groups,
                *fb_item_mds,
                *fb_item_audios,
            ],
        )

    return demo


def launch_app(**kwargs: Any) -> None:
    """Launch ListenLab Gradio server."""
    demo = create_app()
    demo.launch(
        theme=gr.themes.Soft(primary_hue="amber", neutral_hue="slate"),
        css=CUSTOM_CSS,
        allowed_paths=[str(CACHE_DIR)],
        **kwargs,
    )
