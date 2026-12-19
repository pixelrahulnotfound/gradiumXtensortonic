# ListenLab

**Listen → Understand → Answer → Replay → Improve**

ListenLab is an academic listening gym built on Gradium Streaming TTS and Gradium STT. It trains
school, university, and exam-prep students on realistic academic audio - group discussions,
lectures, laboratory procedures, vivas, and group project meetings - and then quizzes them on
what they heard.

This repository is the ListenLab submission for the Gradium voice challenge. The main deliverable
is `gradium-voice-challenge.ipynb`, which walks through the starter exercises, the ListenLab app,
and the competition evaluation and findings.

## Features

- Multi-speaker academic scenarios generated from education level, subject, scenario type,
  topic, difficulty, duration, and language
- Gradium streaming TTS with distinct speaker voices and controlled overlap
- Comprehension challenges with text or spoken answers (Gradium STT)
- Per-skill feedback, weak-skill detection, and a progress dashboard with attempt history
- Gradio interface with Home, Practice Configuration, Listening, Comprehension, Feedback, and
  Progress screens
- Speech-normalization helpers for dates, money, math, units, abbreviations, and decimals
- A live TTS + STT round-trip benchmark suite across academic vocabulary, names, dates, math,
  acronyms, and long sentences

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then set GRADIUM_API_KEY
python app.py
```

The Gradio app starts locally. All exercises are generated live through the Gradium API and audio
is cached under `.audio_cache/`.

### API key

ListenLab reads `GRADIUM_API_KEY` from the environment, or from a `.env` file in the project root
via `python-dotenv`. In a hosted notebook, save the key in the Gradium tab instead. `.env` is
gitignored and must never be committed.

## Notebook

Open `gradium-voice-challenge.ipynb` and run the cells from the top:

1. Starter exercises: pick a voice, speak a sentence, listen to a hard sentence, and fix it.
2. ListenLab: generate a featured exercise and optionally launch the Gradio app inline
   (`launch_ui = True` in the launch cell).
3. Competition evaluation: run the benchmark suite and read the findings section.

The committed notebook contains its executed outputs, including audio, so it can be read without
re-running anything.

## Tests

```bash
pytest -q
```

The tests cover scenario generation across all scenarios and languages, answer evaluation and
history, text normalization, live Gradium synthesis, and Gradio app construction. The live
synthesis test requires a valid `GRADIUM_API_KEY`.

## Benchmarks

```bash
python -m listenlab.benchmark
```

This runs every benchmark case through Gradium TTS and STT, checks a multi-speaker conversation,
and writes `data/benchmark_results.json`.

## Project structure

```
app.py                          Standalone entrypoint for the Gradio app
gradium-voice-challenge.ipynb   Submission notebook (starter + ListenLab + findings)
listenlab/
  config.py                     Constants, catalogs, and paths
  gradium_client.py             Gradium TTS/STT client and text normalization
  scenarios.py                  Academic exercise generation
  evaluation.py                 Answer scoring, feedback, and history
  benchmark.py                  TTS/STT round-trip benchmark suite
  ui.py                         Gradio interface
data/benchmark_results.json     Latest benchmark output
tests/test_listenlab.py         End-to-end tests
```

## License

MIT - see `LICENSE`.
