"""Configuration and constants for ListenLab."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / ".audio_cache"
DATA_DIR = PROJECT_ROOT / "data"
HISTORY_FILE = DATA_DIR / "practice_history.json"

GRADIUM_API_BASE = "https://api.gradium.ai/api"
FIXED_SEED = 42

EDUCATION_LEVELS = [
    "Middle school",
    "High school",
    "Undergraduate",
    "Postgraduate",
    "Competitive examination preparation",
]

SUBJECTS = [
    "Physics",
    "Mathematics",
    "Biology",
    "Chemistry",
    "Computer Science",
    "History",
    "Economics",
    "General knowledge",
    "Custom topic",
]

SCENARIOS = [
    "Group discussion",
    "Lecture",
    "Laboratory",
    "Viva",
    "Group project",
]

SCENARIO_DESCRIPTIONS = {
    "Group discussion": "Two or three speakers debate a concept, challenge assumptions, and reach a conclusion.",
    "Lecture": "An instructor explains a core concept with structured definitions, examples, and key takeaways.",
    "Laboratory": "A lab instructor walks through apparatus, safety steps, measurements, and experimental procedure.",
    "Viva": "An examiner questions a student, probes reasoning, and tests conceptual precision.",
    "Group project": "Students coordinate tasks, resolve blockers, assign owners, and agree on deadlines.",
}

DIFFICULTIES = [
    "Beginner",
    "Intermediate",
    "Advanced",
]

DURATIONS = {
    "Short (30-45s)": (30, 45),
    "Medium (60-90s)": (60, 90),
    "Long (90-120s)": (90, 120),
}

# Verified against Gradium /voices/?include_catalog=true
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "pt": "Portuguese",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "ar": "Arabic",
    "nl": "Dutch",
    "no": "Norwegian",
    "fi": "Finnish",
}

SKILL_CATEGORIES = [
    "Understanding the main idea",
    "Detail retention",
    "Speaker identification",
    "Sequence tracking",
    "Understanding technical terminology",
    "Following disagreements and conclusions",
]

DEFAULT_FEATURED_CONFIG = {
    "education_level": "Undergraduate",
    "subject": "Physics",
    "scenario": "Group discussion",
    "topic": "Newton's second law",
    "difficulty": "Intermediate",
    "duration": "Medium (60-90s)",
    "language": "en",
}
