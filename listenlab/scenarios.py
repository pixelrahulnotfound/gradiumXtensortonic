"""Deterministic academic scenario, transcript, and comprehension question generator."""

from __future__ import annotations

import hashlib
import random
from typing import Any

from listenlab.config import FIXED_SEED


def _make_exercise_id(
    education_level: str,
    subject: str,
    scenario: str,
    topic: str,
    difficulty: str,
    duration: str,
    language: str,
) -> str:
    raw = f"{education_level}|{subject}|{scenario}|{topic}|{difficulty}|{duration}|{language}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def _featured_newtons_second_law(
    difficulty: str = "Intermediate",
    duration: str = "Medium (60-90s)",
    language: str = "en",
) -> dict[str, Any]:
    """Default featured exercise: Undergraduate Physics Group Discussion on Newton's second law."""
    if language == "hi":
        turns = [
            {
                "speaker": "Aarav",
                "role": "Undergraduate Physics Student",
                "text": "माया, अगर हम किसी ट्रॉली पर लगातार बराबर बल लगाएं, तो क्या उसकी रफ्तार एक जैसी नहीं रहनी चाहिए?",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Maya",
                "role": "Undergraduate Physics Student",
                "text": "रुकिए आरव, ऐसा नहीं है। न्यूटन के दूसरे नियम के अनुसार, कुल बल लगाने से त्वरण पैदा होता है, स्थिर वेग नहीं।",
                "pause_before_s": 0.15,
                "overlap": True,
            },
            {
                "speaker": "Aarav",
                "role": "Undergraduate Physics Student",
                "text": "अच्छा, यानी F = ma के हिसाब से अगर बल लगातार लगता रहे, तो गति हर सेकंड बढ़ती जाएगी?",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Maya",
                "role": "Undergraduate Physics Student",
                "text": "बिल्कुल। मान लीजिए तीन किलोग्राम की वस्तु पर बारह न्यूटन का बल लगता है, तो त्वरण चार मीटर प्रति सेकंड वर्ग होगा।",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Aarav",
                "role": "Undergraduate Physics Student",
                "text": "और अगर हम उसी बारह न्यूटन बल के साथ द्रव्यमान दोगुना करके छह किलोग्राम कर दें, तो त्वरण घटकर दो मीटर प्रति सेकंड वर्ग रह जाएगा।",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Maya",
                "role": "Undergraduate Physics Student",
                "text": "सही कहा। अब हम दोनों सहमत हैं कि निश्चित बल के लिए त्वरण द्रव्यमान के व्युत्क्रमानुपाती होता है।",
                "pause_before_s": 0.25,
                "overlap": False,
            },
        ]
        questions = [
            {
                "id": "q1",
                "type": "mcq",
                "question_category": "Main idea",
                "skill_tag": "Understanding the main idea",
                "prompt": "इस चर्चा का मुख्य विषय क्या है?",
                "options": [
                    "न्यूटन के दूसरे नियम के तहत बल, द्रव्यमान और त्वरण का संबंध",
                    "घर्षण बल और ऊष्मा ऊर्जा का रूपांतरण",
                    "गुरुत्वाकर्षण और ग्रहों की कक्षाएँ",
                    "संवेग संरक्षण का नियम",
                ],
                "correct_answer": "न्यूटन के दूसरे नियम के तहत बल, द्रव्यमान और त्वरण का संबंध",
                "accepted_answers": ["बल, द्रव्यमान और त्वरण का संबंध"],
                "explanation": "दोनों छात्र F = ma और बल, द्रव्यमान तथा त्वरण के संबंध पर चर्चा करते हैं।",
                "evidence_turn_index": 2,
                "evidence_sentence": "अच्छा, यानी F = ma के हिसाब से अगर बल लगातार लगता रहे, तो गति हर सेकंड बढ़ती जाएगी?",
            },
            {
                "id": "q2",
                "type": "mcq",
                "question_category": "Speaker attribution",
                "skill_tag": "Speaker identification",
                "prompt": "शुरुआत में किसने गलत धारणा रखी कि लगातार बल से वेग स्थिर रहता है?",
                "options": ["आरव", "माया", "दोनों ने", "प्रोफेसर ने"],
                "correct_answer": "आरव",
                "accepted_answers": ["Aarav", "आरव"],
                "explanation": "आरव ने शुरुआत में पूछा कि बराबर बल लगाने पर रफ्तार एक जैसी क्यों नहीं रहती।",
                "evidence_turn_index": 0,
                "evidence_sentence": "माया, अगर हम किसी ट्रॉली पर लगातार बराबर बल लगाएं, तो क्या उसकी रफ्तार एक जैसी नहीं रहनी चाहिए?",
            },
            {
                "id": "q3",
                "type": "short_answer",
                "question_category": "Detail recall",
                "skill_tag": "Detail retention",
                "prompt": "तीन किलोग्राम की वस्तु पर बारह न्यूटन का बल लगाने पर कितना त्वरण (m/s² में) प्राप्त हुआ?",
                "options": [],
                "correct_answer": "4",
                "accepted_answers": ["4", "4 m/s^2", "चार", "4 मीटर प्रति सेकंड वर्ग"],
                "explanation": "माया ने बताया कि 12 न्यूटन / 3 किलोग्राम = 4 मीटर प्रति सेकंड वर्ग।",
                "evidence_turn_index": 3,
                "evidence_sentence": "मान लीजिए तीन किलोग्राम की वस्तु पर बारह न्यूटन का बल लगता है, तो त्वरण चार मीटर प्रति सेकंड वर्ग होगा।",
            },
            {
                "id": "q4",
                "type": "mcq",
                "question_category": "Correction",
                "skill_tag": "Understanding technical terminology",
                "prompt": "माया ने आरव की धारणा को किस समीकरण से सुधारा?",
                "options": ["F = ma", "E = mc^2", "p = mv", "v = u + at"],
                "correct_answer": "F = ma",
                "accepted_answers": ["F = ma", "F equals ma"],
                "explanation": "माया ने स्पष्ट किया कि कुल बल त्वरण पैदा करता है और F = ma लागू होता है।",
                "evidence_turn_index": 1,
                "evidence_sentence": "रुकिए आरव, ऐसा नहीं है। न्यूटन के दूसरे नियम के अनुसार, कुल बल लगाने से त्वरण पैदा होता है, स्थिर वेग नहीं।",
            },
            {
                "id": "q5",
                "type": "mcq",
                "question_category": "Decision tracking",
                "skill_tag": "Following disagreements and conclusions",
                "prompt": "अंत में दोनों किस निष्कर्ष पर सहमत हुए?",
                "options": [
                    "निश्चित बल के लिए त्वरण द्रव्यमान के व्युत्क्रमानुपाती होता है",
                    "द्रव्यमान बढ़ाने से त्वरण बढ़ता है",
                    "स्थिर बल से वेग स्थिर रहता है",
                    "बल द्रव्यमान पर निर्भर नहीं करता",
                ],
                "correct_answer": "निश्चित बल के लिए त्वरण द्रव्यमान के व्युत्क्रमानुपाती होता है",
                "accepted_answers": ["त्वरण द्रव्यमान के व्युत्क्रमानुपाती होता है"],
                "explanation": "अंत में दोनों सहमत हुए कि निश्चित बल के लिए द्रव्यमान दोगुना करने पर त्वरण आधा हो जाता है।",
                "evidence_turn_index": 5,
                "evidence_sentence": "अब हम दोनों सहमत हैं कि निश्चित बल के लिए त्वरण द्रव्यमान के व्युत्क्रमानुपाती होता है।",
            },
        ]
        return {
            "exercise_id": _make_exercise_id("Undergraduate", "Physics", "Group discussion", "Newton's second law", difficulty, duration, language),
            "title": "Newton's Second Law: Force, Mass, and Acceleration",
            "education_level": "Undergraduate",
            "subject": "Physics",
            "scenario": "Group discussion",
            "topic": "Newton's second law",
            "difficulty": difficulty,
            "duration_label": duration,
            "language": language,
            "learning_objective": "Distinguish constant velocity from constant acceleration under a net force and apply F = ma.",
            "key_facts": [
                "A net force produces acceleration, not constant velocity.",
                "F = ma (a = F / m).",
                "12 N on 3 kg yields 4 m/s^2; doubling mass to 6 kg halves acceleration to 2 m/s^2.",
            ],
            "must_remember_detail": "12 N applied to 3 kg produces 4 m/s^2, and doubling mass to 6 kg halves acceleration to 2 m/s^2.",
            "speakers": ["Aarav", "Maya"],
            "turns": turns,
            "questions": questions,
        }

    turns = [
        {
            "speaker": "Aarav",
            "role": "Undergraduate Physics Student",
            "text": "Maya, if we keep pushing a lab cart with a constant net force, shouldn't it just move at a constant velocity?",
            "pause_before_s": 0.0,
            "overlap": False,
        },
        {
            "speaker": "Maya",
            "role": "Undergraduate Physics Student",
            "text": "Wait, hold on Aarav—that is a classic misconception. Under Newton's second law, a constant net force produces constant acceleration, not constant velocity.",
            "pause_before_s": 0.12,
            "overlap": True,
        },
        {
            "speaker": "Aarav",
            "role": "Undergraduate Physics Student",
            "text": "Oh right, because F = ma! So as long as the net force is non-zero, the cart keeps speeding up every second.",
            "pause_before_s": 0.28,
            "overlap": False,
        },
        {
            "speaker": "Maya",
            "role": "Undergraduate Physics Student",
            "text": "Exactly. Take a quick numerical example: if a net force of 12 Newtons acts on a 3 kilogram cart, the acceleration is 4 m/s^2.",
            "pause_before_s": 0.28,
            "overlap": False,
        },
        {
            "speaker": "Aarav",
            "role": "Undergraduate Physics Student",
            "text": "Got it. And if we double the mass to 6 kilograms while keeping the same 12 Newton force, the acceleration drops in half to 2 m/s^2.",
            "pause_before_s": 0.25,
            "overlap": False,
        },
        {
            "speaker": "Maya",
            "role": "Undergraduate Physics Student",
            "text": "Yes, that settles it. For a fixed net force, acceleration is inversely proportional to mass.",
            "pause_before_s": 0.25,
            "overlap": False,
        },
    ]

    if duration.startswith("Short"):
        turns = turns[:4] + [turns[-1]]

    questions = [
        {
            "id": "q1",
            "type": "mcq",
            "question_category": "Main idea",
            "skill_tag": "Understanding the main idea",
            "prompt": "What was the conversation primarily about?",
            "options": [
                "How net force, mass, and acceleration relate under Newton's second law",
                "How friction converts kinetic energy into thermal energy",
                "Why gravitational force varies with altitude",
                "How elastic collisions conserve momentum",
            ],
            "correct_answer": "How net force, mass, and acceleration relate under Newton's second law",
            "accepted_answers": ["Newton's second law", "relationship between force, mass and acceleration"],
            "explanation": "Aarav and Maya examine Newton's second law (F = ma) and how force and mass determine acceleration.",
            "evidence_turn_index": 1,
            "evidence_sentence": "Under Newton's second law, a constant net force produces constant acceleration, not constant velocity.",
        },
        {
            "id": "q2",
            "type": "mcq",
            "question_category": "Speaker attribution",
            "skill_tag": "Speaker identification",
            "prompt": "Who initially made the incorrect assumption that a constant force causes constant velocity?",
            "options": ["Aarav", "Maya", "Both Aarav and Maya", "Their lab instructor"],
            "correct_answer": "Aarav",
            "accepted_answers": ["Aarav"],
            "explanation": "Aarav opened by asking whether a constant net force makes a cart move at a constant velocity.",
            "evidence_turn_index": 0,
            "evidence_sentence": "Maya, if we keep pushing a lab cart with a constant net force, shouldn't it just move at a constant velocity?",
        },
        {
            "id": "q3",
            "type": "short_answer",
            "question_category": "Detail recall",
            "skill_tag": "Detail retention",
            "prompt": "In the numerical example, what acceleration (in m/s^2) did a 12 Newton force produce on a 3 kilogram cart?",
            "options": [],
            "correct_answer": "4",
            "accepted_answers": ["4", "4 m/s^2", "4 m/s2", "4 meters per second squared", "four"],
            "explanation": "Using a = F / m, 12 Newtons divided by 3 kilograms equals 4 m/s^2.",
            "evidence_turn_index": 3,
            "evidence_sentence": "Take a quick numerical example: if a net force of 12 Newtons acts on a 3 kilogram cart, the acceleration is 4 m/s^2.",
        },
        {
            "id": "q4",
            "type": "mcq",
            "question_category": "Correction",
            "skill_tag": "Understanding technical terminology",
            "prompt": "How did Maya correct Aarav's initial assumption?",
            "options": [
                "She explained that a constant net force produces constant acceleration, governed by F = ma",
                "She argued that velocity only increases when mass decreases",
                "She stated that net force is independent of mass",
                "She claimed that acceleration is proportional to mass",
            ],
            "correct_answer": "She explained that a constant net force produces constant acceleration, governed by F = ma",
            "accepted_answers": ["constant net force produces constant acceleration", "F = ma"],
            "explanation": "Maya interrupted to clarify that net force produces acceleration rather than constant velocity, which Aarav then connected to F = ma.",
            "evidence_turn_index": 1,
            "evidence_sentence": "Under Newton's second law, a constant net force produces constant acceleration, not constant velocity.",
        },
        {
            "id": "q5",
            "type": "mcq",
            "question_category": "Decision tracking",
            "skill_tag": "Following disagreements and conclusions",
            "prompt": "What final conclusion did the two students agree on?",
            "options": [
                "For a fixed net force, acceleration is inversely proportional to mass",
                "Doubling mass doubles acceleration when force is constant",
                "A constant force keeps velocity unchanged",
                "Mass has no effect on a cart's acceleration",
            ],
            "correct_answer": "For a fixed net force, acceleration is inversely proportional to mass",
            "accepted_answers": ["acceleration is inversely proportional to mass"],
            "explanation": "At the end of the discussion, both agreed that for a fixed net force, acceleration is inversely proportional to mass.",
            "evidence_turn_index": len(turns) - 1,
            "evidence_sentence": "For a fixed net force, acceleration is inversely proportional to mass.",
        },
    ]

    return {
        "exercise_id": _make_exercise_id("Undergraduate", "Physics", "Group discussion", "Newton's second law", difficulty, duration, language),
        "title": "Newton's Second Law: Force, Mass, and Acceleration",
        "education_level": "Undergraduate",
        "subject": "Physics",
        "scenario": "Group discussion",
        "topic": "Newton's second law",
        "difficulty": difficulty,
        "duration_label": duration,
        "language": language,
        "learning_objective": "Distinguish constant velocity from constant acceleration under a net force and apply F = ma.",
        "key_facts": [
            "A constant net force produces constant acceleration, not constant velocity.",
            "Newton's second law is F = ma.",
            "12 N on a 3 kg cart produces 4 m/s^2; on a 6 kg cart it produces 2 m/s^2.",
        ],
        "must_remember_detail": "12 Newtons on 3 kilograms produces 4 m/s^2 (and 2 m/s^2 on 6 kilograms).",
        "speakers": ["Aarav", "Maya"],
        "turns": turns,
        "questions": questions,
    }


def _featured_laboratory_titration(
    education_level: str = "Undergraduate",
    difficulty: str = "Intermediate",
    duration: str = "Medium (60-90s)",
    language: str = "en",
) -> dict[str, Any]:
    """Curated Laboratory scenario: Acid-Base Titration procedure."""
    turns = [
        {
            "speaker": "Dr. Nair",
            "role": "Chemistry Lab Instructor",
            "text": "Welcome to the analytical chemistry lab. Today we are determining the molarity of an unknown HCl solution using 0.10 molar NaOH.",
            "pause_before_s": 0.0,
            "overlap": False,
        },
        {
            "speaker": "Dr. Nair",
            "role": "Chemistry Lab Instructor",
            "text": "First, put on your safety goggles and rinse the 50 milliliter burette with a small amount of the NaOH titrant before filling it.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Dr. Nair",
            "role": "Chemistry Lab Instructor",
            "text": "Second, pipette exactly 25.0 milliliters of the unknown HCl into a clean conical flask and add three drops of phenolphthalein indicator.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Dr. Nair",
            "role": "Chemistry Lab Instructor",
            "text": "Add NaOH slowly while swirling the flask. Near the endpoint, add it drop by drop until a faint pink color persists for at least 30 seconds.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Dr. Nair",
            "role": "Chemistry Lab Instructor",
            "text": "Record the final burette reading to two decimal places; if it takes 22.5 milliliters of NaOH, your acid concentration is 0.09 molar.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
    ]
    questions = [
        {
            "id": "q1",
            "type": "mcq",
            "question_category": "Main idea",
            "skill_tag": "Understanding the main idea",
            "prompt": "What is the goal of this laboratory procedure?",
            "options": [
                "To determine the molarity of an unknown HCl solution by titration with NaOH",
                "To separate two immiscible liquids by distillation",
                "To measure the boiling point elevation of saltwater",
                "To synthesize aspirin from salicylic acid",
            ],
            "correct_answer": "To determine the molarity of an unknown HCl solution by titration with NaOH",
            "accepted_answers": ["determine the molarity of HCl", "acid-base titration"],
            "explanation": "Dr. Nair states that the lab determines the molarity of an unknown HCl solution using 0.10 M NaOH.",
            "evidence_turn_index": 0,
            "evidence_sentence": "Today we are determining the molarity of an unknown HCl solution using 0.10 molar NaOH.",
        },
        {
            "id": "q2",
            "type": "mcq",
            "question_category": "Sequence",
            "skill_tag": "Sequence tracking",
            "prompt": "What must you do immediately after putting on safety goggles?",
            "options": [
                "Rinse the 50 milliliter burette with a small amount of NaOH titrant",
                "Add three drops of phenolphthalein to the burette",
                "Record the final burette reading",
                "Heat the conical flask on a hot plate",
            ],
            "correct_answer": "Rinse the 50 milliliter burette with a small amount of NaOH titrant",
            "accepted_answers": ["rinse the burette with NaOH"],
            "explanation": "The first procedural step after goggles is rinsing the 50 mL burette with NaOH before filling it.",
            "evidence_turn_index": 1,
            "evidence_sentence": "First, put on your safety goggles and rinse the 50 milliliter burette with a small amount of the NaOH titrant before filling it.",
        },
        {
            "id": "q3",
            "type": "short_answer",
            "question_category": "Detail recall",
            "skill_tag": "Detail retention",
            "prompt": "How many drops of phenolphthalein indicator should be added to the conical flask?",
            "options": [],
            "correct_answer": "3",
            "accepted_answers": ["3", "three", "3 drops", "three drops"],
            "explanation": "Dr. Nair specifies adding three drops of phenolphthalein indicator.",
            "evidence_turn_index": 2,
            "evidence_sentence": "Second, pipette exactly 25.0 milliliters of the unknown HCl into a clean conical flask and add three drops of phenolphthalein indicator.",
        },
        {
            "id": "q4",
            "type": "mcq",
            "question_category": "Cause and effect",
            "skill_tag": "Understanding technical terminology",
            "prompt": "How do you know the titration has reached its endpoint?",
            "options": [
                "A faint pink color persists for at least 30 seconds",
                "The solution turns dark blue immediately",
                "Gas bubbles stop forming in the flask",
                "The temperature rises by 10 degrees Celsius",
            ],
            "correct_answer": "A faint pink color persists for at least 30 seconds",
            "accepted_answers": ["faint pink color persists for at least 30 seconds"],
            "explanation": "With phenolphthalein, the endpoint is reached when a faint pink color persists for 30 seconds.",
            "evidence_turn_index": 3,
            "evidence_sentence": "Near the endpoint, add it drop by drop until a faint pink color persists for at least 30 seconds.",
        },
    ]
    return {
        "exercise_id": _make_exercise_id(education_level, "Chemistry", "Laboratory", "Acid-base titration", difficulty, duration, language),
        "title": "Laboratory Procedure: Acid-Base Titration",
        "education_level": education_level,
        "subject": "Chemistry",
        "scenario": "Laboratory",
        "topic": "Acid-base titration",
        "difficulty": difficulty,
        "duration_label": duration,
        "language": language,
        "learning_objective": "Follow volumetric titration sequence, indicator endpoint criteria, and molarity calculation.",
        "key_facts": [
            "Titrant is 0.10 M NaOH in a 50 mL burette.",
            "Sample is 25.0 mL unknown HCl with 3 drops of phenolphthalein.",
            "Endpoint: faint pink color persisting for 30 seconds; 22.5 mL NaOH gives 0.09 M HCl.",
        ],
        "must_remember_detail": "25.0 mL of HCl with 3 drops of phenolphthalein; faint pink persists for 30 seconds.",
        "speakers": ["Dr. Nair"],
        "turns": turns,
        "questions": questions,
    }


def _featured_lecture_algorithms(
    education_level: str = "Undergraduate",
    difficulty: str = "Intermediate",
    duration: str = "Medium (60-90s)",
    language: str = "en",
) -> dict[str, Any]:
    """Curated Lecture scenario: Merge Sort & Divide-and-Conquer."""
    turns = [
        {
            "speaker": "Prof. Elena Vance",
            "role": "Computer Science Lecturer",
            "text": "Today we are examining Merge Sort, a classic divide-and-conquer sorting algorithm designed by John von Neumann in 1945.",
            "pause_before_s": 0.0,
            "overlap": False,
        },
        {
            "speaker": "Prof. Elena Vance",
            "role": "Computer Science Lecturer",
            "text": "Merge Sort works in two phases: first, recursively split an array of size n into two halves until each subarray has length 1.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Prof. Elena Vance",
            "role": "Computer Science Lecturer",
            "text": "Second, merge pairs of sorted subarrays back together by comparing their front elements in linear time.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Prof. Elena Vance",
            "role": "Computer Science Lecturer",
            "text": "Because the array is halved at each level, there are log base 2 of n levels, and each level performs O(n) comparisons, giving O(n log n) worst-case time.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
        {
            "speaker": "Prof. Elena Vance",
            "role": "Computer Science Lecturer",
            "text": "Keep in mind the trade-off: unlike in-place QuickSort, standard Merge Sort requires O(n) auxiliary memory for temporary arrays.",
            "pause_before_s": 0.30,
            "overlap": False,
        },
    ]
    questions = [
        {
            "id": "q1",
            "type": "mcq",
            "question_category": "Main idea",
            "skill_tag": "Understanding the main idea",
            "prompt": "What is the primary focus of this lecture?",
            "options": [
                "How Merge Sort works and its time and space complexity",
                "How hash tables resolve collisions using chaining",
                "Why Dijkstra's algorithm fails on negative edge weights",
                "How binary search trees balance themselves",
            ],
            "correct_answer": "How Merge Sort works and its time and space complexity",
            "accepted_answers": ["Merge Sort", "Merge Sort time and space complexity"],
            "explanation": "Prof. Vance explains Merge Sort's divide-and-conquer phases, O(n log n) time, and O(n) space trade-off.",
            "evidence_turn_index": 0,
            "evidence_sentence": "Today we are examining Merge Sort, a classic divide-and-conquer sorting algorithm designed by John von Neumann in 1945.",
        },
        {
            "id": "q2",
            "type": "short_answer",
            "question_category": "Detail recall",
            "skill_tag": "Detail retention",
            "prompt": "In what year did John von Neumann design Merge Sort?",
            "options": [],
            "correct_answer": "1945",
            "accepted_answers": ["1945"],
            "explanation": "The lecture states that John von Neumann designed Merge Sort in 1945.",
            "evidence_turn_index": 0,
            "evidence_sentence": "Today we are examining Merge Sort, a classic divide-and-conquer sorting algorithm designed by John von Neumann in 1945.",
        },
        {
            "id": "q3",
            "type": "mcq",
            "question_category": "Cause and effect",
            "skill_tag": "Understanding technical terminology",
            "prompt": "Why does Merge Sort have O(n log n) worst-case time complexity?",
            "options": [
                "There are log base 2 of n levels, and each level performs O(n) comparisons",
                "It scans the array n times sequentially",
                "It uses O(1) memory with no recursion",
                "It only splits the array once",
            ],
            "correct_answer": "There are log base 2 of n levels, and each level performs O(n) comparisons",
            "accepted_answers": ["log n levels and O(n) comparisons per level"],
            "explanation": "Halving the array creates log2(n) recursion levels, each doing O(n) merge work.",
            "evidence_turn_index": 3,
            "evidence_sentence": "Because the array is halved at each level, there are log base 2 of n levels, and each level performs O(n) comparisons, giving O(n log n) worst-case time.",
        },
        {
            "id": "q4",
            "type": "mcq",
            "question_category": "Inference",
            "skill_tag": "Detail retention",
            "prompt": "What is the main memory trade-off of standard Merge Sort compared to in-place QuickSort?",
            "options": [
                "It requires O(n) auxiliary memory for temporary arrays",
                "It requires O(n^2) stack space",
                "It cannot sort negative numbers",
                "It is unstable on duplicate keys",
            ],
            "correct_answer": "It requires O(n) auxiliary memory for temporary arrays",
            "accepted_answers": ["O(n) auxiliary memory"],
            "explanation": "Prof. Vance notes that standard Merge Sort requires O(n) auxiliary memory.",
            "evidence_turn_index": 4,
            "evidence_sentence": "Keep in mind the trade-off: unlike in-place QuickSort, standard Merge Sort requires O(n) auxiliary memory for temporary arrays.",
        },
    ]
    return {
        "exercise_id": _make_exercise_id(education_level, "Computer Science", "Lecture", "Merge Sort and divide-and-conquer", difficulty, duration, language),
        "title": "Lecture: Merge Sort & Divide-and-Conquer",
        "education_level": education_level,
        "subject": "Computer Science",
        "scenario": "Lecture",
        "topic": "Merge Sort and divide-and-conquer",
        "difficulty": difficulty,
        "duration_label": duration,
        "language": language,
        "learning_objective": "Understand the split-and-merge phases of Merge Sort and why it achieves O(n log n) time with O(n) space.",
        "key_facts": [
            "Designed by John von Neumann in 1945.",
            "Worst-case time complexity is O(n log n).",
            "Auxiliary space complexity is O(n).",
        ],
        "must_remember_detail": "Designed in 1945; O(n log n) worst-case time and O(n) auxiliary memory.",
        "speakers": ["Prof. Elena Vance"],
        "turns": turns,
        "questions": questions,
    }


# Structured knowledge bank for deterministic generation across subjects & levels
SUBJECT_TOPICS: dict[str, dict[str, Any]] = {
    "Physics": {
        "topic": "Newton's second law",
        "concept": "net force equals mass times acceleration (F = ma)",
        "num_fact": "12 Newtons on 3 kilograms produces 4 m/s^2",
        "num_answer": "4",
        "misconception": "constant net force produces constant velocity",
        "correction": "a constant net force produces constant acceleration",
        "term": "inverse proportionality between acceleration and mass",
    },
    "Mathematics": {
        "topic": "Bayes' Theorem in conditional probability",
        "concept": "updating prior probability using likelihood and evidence",
        "num_fact": "a test with 95 percent sensitivity and 2 percent base rate yields a posterior near 33 percent",
        "num_answer": "95",
        "misconception": "a 95 percent accurate test means a 95 percent chance of having the condition",
        "correction": "you must weight the true positive rate by the 2 percent base rate",
        "term": "posterior probability",
    },
    "Biology": {
        "topic": "Enzyme kinetics and Michaelis-Menten behavior",
        "concept": "reaction rate saturates at Vmax as substrate concentration increases",
        "num_fact": "Km is the substrate concentration at 50 percent of Vmax, here 0.4 millimolar",
        "num_answer": "50",
        "misconception": "enzyme reaction rate increases linearly forever with more substrate",
        "correction": "active sites saturate once all enzyme molecules are bound",
        "term": "Michaelis constant Km",
    },
    "Chemistry": {
        "topic": "Acid-base titration and equivalence point",
        "concept": "neutralizing a known volume of acid using a standard base titrant",
        "num_fact": "25.0 milliliters of HCl neutralized by 22.5 milliliters of 0.10 molar NaOH gives 0.09 molar acid",
        "num_answer": "25.0",
        "misconception": "the equivalence point always occurs at pH 7.0 for every titration",
        "correction": "weak-acid strong-base titrations have an equivalence point above pH 7.0",
        "term": "equivalence point",
    },
    "Computer Science": {
        "topic": "Merge Sort and divide-and-conquer",
        "concept": "splitting an array in half recursively and merging sorted halves in linear time",
        "num_fact": "Merge Sort achieves O(n log n) worst-case time and uses O(n) auxiliary space",
        "num_answer": "O(n log n)",
        "misconception": "Merge Sort runs in-place using O(1) extra memory",
        "correction": "standard array-based Merge Sort requires O(n) temporary memory",
        "term": "divide-and-conquer recurrence",
    },
    "History": {
        "topic": "The Bretton Woods Conference of 1944",
        "concept": "establishing postwar monetary stability, the IMF, and the World Bank",
        "num_fact": "44 Allied nations met in July 1944 and pegged currencies to the US dollar at 35 dollars per ounce of gold",
        "num_answer": "44",
        "misconception": "the Bretton Woods system was created after the 1973 oil crisis",
        "correction": "it was signed in July 1944 before World War II ended",
        "term": "convertible gold-exchange standard",
    },
    "Economics": {
        "topic": "Price elasticity of demand",
        "concept": "measuring percentage change in quantity demanded divided by percentage change in price",
        "num_fact": "if a 10 percent price rise cuts quantity demanded by 20 percent, elasticity is minus 2.0",
        "num_answer": "20",
        "misconception": "raising prices always increases total revenue",
        "correction": "when demand is elastic, raising prices reduces total revenue",
        "term": "elastic demand",
    },
    "General knowledge": {
        "topic": "How GPS trilateration determines position",
        "concept": "measuring signal travel time from at least four satellites to solve for position and clock offset",
        "num_fact": "light travels roughly 300,000 kilometers per second, so a 1 microsecond clock error creates a 300 meter range error",
        "num_answer": "4",
        "misconception": "only two satellites are needed for a 3D GPS fix",
        "correction": "four satellites are required to solve for x, y, z, and receiver clock bias",
        "term": "satellite trilateration",
    },
}


def _generate_templated_exercise(
    education_level: str,
    subject: str,
    scenario: str,
    topic: str,
    difficulty: str,
    duration: str,
    language: str,
) -> dict[str, Any]:
    """Generate a coherent, structured academic exercise for any configuration."""
    rng = random.Random(FIXED_SEED)
    bank = SUBJECT_TOPICS.get(subject, SUBJECT_TOPICS["General knowledge"])
    effective_topic = topic.strip() if topic and topic.strip() else bank["topic"]

    # Adjust phrasing slightly by education level
    level_prefix = {
        "Middle school": "In today's middle-school class",
        "High school": "In this high-school session",
        "Undergraduate": "In this undergraduate seminar",
        "Postgraduate": "In this graduate research seminar",
        "Competitive examination preparation": "For your competitive exam prep",
    }.get(education_level, "In this academic session")

    if scenario == "Group discussion":
        speakers = ["Rohan", "Ananya"]
        turns = [
            {
                "speaker": "Rohan",
                "role": f"{education_level} Student",
                "text": f"{level_prefix}, we are reviewing {effective_topic}. I thought {bank['misconception']}.",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Ananya",
                "role": f"{education_level} Student",
                "text": f"Actually Rohan, let me jump in—that is incorrect. Instead, {bank['correction']}.",
                "pause_before_s": 0.12,
                "overlap": True,
            },
            {
                "speaker": "Rohan",
                "role": f"{education_level} Student",
                "text": f"I see! So the key principle of {effective_topic} is {bank['concept']}.",
                "pause_before_s": 0.28,
                "overlap": False,
            },
            {
                "speaker": "Ananya",
                "role": f"{education_level} Student",
                "text": f"Yes, and remember the quantitative benchmark: {bank['num_fact']}.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Rohan",
                "role": f"{education_level} Student",
                "text": f"Agreed. Understanding {bank['term']} resolves the confusion completely.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
        ]
    elif scenario == "Viva":
        speakers = ["Prof. Verma", "Kabir"]
        turns = [
            {
                "speaker": "Prof. Verma",
                "role": "Examiner",
                "text": f"Kabir, {level_prefix.lower()}, explain the core idea behind {effective_topic}.",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Kabir",
                "role": "Candidate",
                "text": f"At first glance some assume {bank['misconception']}, but in fact {bank['concept']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Prof. Verma",
                "role": "Examiner",
                "text": f"Good. Can you give a concrete numerical detail demonstrating {bank['term']}?",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Kabir",
                "role": "Candidate",
                "text": f"Certainly: {bank['num_fact']}. That is why {bank['correction']}.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Prof. Verma",
                "role": "Examiner",
                "text": "Precise answer. Let us conclude the viva there.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
        ]
    elif scenario == "Group project":
        speakers = ["Siddharth", "Meera", "Zoya"]
        turns = [
            {
                "speaker": "Siddharth",
                "role": "Project Lead",
                "text": f"Team, our {subject} project focuses on {effective_topic}. We need our analysis ready by Friday at 4 PM.",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Meera",
                "role": "Data Analyst",
                "text": f"I initially assumed {bank['misconception']}, which skewed our draft model.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Zoya",
                "role": "Reviewer",
                "text": f"Hold on Meera—we caught that just in time. Remember that {bank['correction']}.",
                "pause_before_s": 0.12,
                "overlap": True,
            },
            {
                "speaker": "Meera",
                "role": "Data Analyst",
                "text": f"Right, I will update the calculations using {bank['num_fact']}.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
            {
                "speaker": "Siddharth",
                "role": "Project Lead",
                "text": f"Great. Meera owns the revised calculations, Zoya verifies {bank['term']}, and I will compile the final slides.",
                "pause_before_s": 0.25,
                "overlap": False,
            },
        ]
    elif scenario == "Laboratory":
        speakers = ["Lab Instructor"]
        turns = [
            {
                "speaker": "Lab Instructor",
                "role": f"{subject} Lab Instructor",
                "text": f"{level_prefix}, this laboratory exercise investigates {effective_topic}.",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Lab Instructor",
                "role": f"{subject} Lab Instructor",
                "text": f"Step one: calibrate your instruments and verify safety precautions before measuring {bank['term']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Lab Instructor",
                "role": f"{subject} Lab Instructor",
                "text": f"Step two: record your observations carefully, keeping in mind that {bank['concept']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Lab Instructor",
                "role": f"{subject} Lab Instructor",
                "text": f"As a reference check, {bank['num_fact']}. Avoid assuming that {bank['misconception']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
        ]
    else:  # Lecture
        speakers = ["Prof. Sen"]
        turns = [
            {
                "speaker": "Prof. Sen",
                "role": f"{subject} Lecturer",
                "text": f"{level_prefix}, we will focus on {effective_topic}.",
                "pause_before_s": 0.0,
                "overlap": False,
            },
            {
                "speaker": "Prof. Sen",
                "role": f"{subject} Lecturer",
                "text": f"The core principle is {bank['concept']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Prof. Sen",
                "role": f"{subject} Lecturer",
                "text": f"Students often think {bank['misconception']}, but in reality {bank['correction']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
            {
                "speaker": "Prof. Sen",
                "role": f"{subject} Lecturer",
                "text": f"To make this concrete: {bank['num_fact']}. Always connect this back to {bank['term']}.",
                "pause_before_s": 0.30,
                "overlap": False,
            },
        ]

    if duration.startswith("Long") and len(turns) >= 4:
        turns.append(
            {
                "speaker": speakers[-1],
                "role": turns[-1]["role"],
                "text": f"Finally, for your {difficulty.lower()} review, make sure you can explain why {bank['correction']} without relying on memorized shortcuts.",
                "pause_before_s": 0.30,
                "overlap": False,
            }
        )

    # Build 4-5 unambiguous questions grounded in the generated turns
    questions: list[dict[str, Any]] = [
        {
            "id": "q1",
            "type": "mcq",
            "question_category": "Main idea",
            "skill_tag": "Understanding the main idea",
            "prompt": f"What is the primary topic of this {scenario.lower()}?",
            "options": [
                effective_topic,
                "Thermodynamic entropy in closed systems",
                "Monetary policy during hyperinflation",
                "Cellular respiration in mitochondria",
            ],
            "correct_answer": effective_topic,
            "accepted_answers": [effective_topic],
            "explanation": f"The {scenario.lower()} centers on {effective_topic} ({bank['concept']}).",
            "evidence_turn_index": 0,
            "evidence_sentence": turns[0]["text"],
        },
        {
            "id": "q2",
            "type": "mcq",
            "question_category": "Correction",
            "skill_tag": "Understanding technical terminology",
            "prompt": "Which correction or key clarification was emphasized?",
            "options": [
                bank["correction"].capitalize(),
                bank["misconception"].capitalize(),
                "Experimental measurements should be rounded to the nearest hundred",
                "No quantitative benchmark applies to this topic",
            ],
            "correct_answer": bank["correction"].capitalize(),
            "accepted_answers": [bank["correction"]],
            "explanation": f"The speaker clarified that {bank['correction']}, rather than {bank['misconception']}.",
            "evidence_turn_index": 1 if len(turns) > 1 else 0,
            "evidence_sentence": turns[1]["text"] if len(turns) > 1 else turns[0]["text"],
        },
        {
            "id": "q3",
            "type": "short_answer",
            "question_category": "Detail recall",
            "skill_tag": "Detail retention",
            "prompt": f"What key numerical value or expression was stated in: \"{bank['num_fact'][:45]}...\"? (Enter the main number/expression)",
            "options": [],
            "correct_answer": bank["num_answer"],
            "accepted_answers": [bank["num_answer"]],
            "explanation": f"The audio explicitly stated: {bank['num_fact']}.",
            "evidence_turn_index": 3 if len(turns) > 3 else len(turns) - 1,
            "evidence_sentence": turns[3]["text"] if len(turns) > 3 else turns[-1]["text"],
        },
    ]

    if len(speakers) > 1:
        questions.append(
            {
                "id": "q4",
                "type": "mcq",
                "question_category": "Speaker attribution",
                "skill_tag": "Speaker identification",
                "prompt": f"Which speaker introduced the correction that {bank['correction']}?",
                "options": list(dict.fromkeys(speakers + ["External guest"])),
                "correct_answer": speakers[1] if scenario != "Group project" else "Zoya",
                "accepted_answers": [speakers[1] if scenario != "Group project" else "Zoya"],
                "explanation": f"{speakers[1] if scenario != 'Group project' else 'Zoya'} stated the correction directly.",
                "evidence_turn_index": 2 if scenario == "Group project" else (3 if scenario == "Viva" else 1),
                "evidence_sentence": turns[2 if scenario == "Group project" else (3 if scenario == "Viva" else 1)]["text"],
            }
        )
    else:
        questions.append(
            {
                "id": "q4",
                "type": "mcq",
                "question_category": "Sequence",
                "skill_tag": "Sequence tracking",
                "prompt": "What was presented first in the audio?",
                "options": [
                    f"Introducing {effective_topic}",
                    f"Giving the numerical benchmark ({bank['num_fact']})",
                    "Summarizing the final review advice",
                    "Comparing unrelated historical events",
                ],
                "correct_answer": f"Introducing {effective_topic}",
                "accepted_answers": [effective_topic],
                "explanation": f"The speaker opened by introducing {effective_topic}.",
                "evidence_turn_index": 0,
                "evidence_sentence": turns[0]["text"],
            }
        )

    rng.shuffle(questions[0]["options"])
    return {
        "exercise_id": _make_exercise_id(education_level, subject, scenario, effective_topic, difficulty, duration, language),
        "title": f"{subject} ({scenario}): {effective_topic}",
        "education_level": education_level,
        "subject": subject,
        "scenario": scenario,
        "topic": effective_topic,
        "difficulty": difficulty,
        "duration_label": duration,
        "language": language,
        "learning_objective": f"Understand {effective_topic} ({bank['concept']}) at the {education_level.lower()} level.",
        "key_facts": [bank["concept"], bank["correction"], bank["num_fact"]],
        "must_remember_detail": bank["num_fact"],
        "speakers": speakers,
        "turns": turns,
        "questions": questions,
    }


def validate_exercise(exercise: dict[str, Any]) -> dict[str, Any]:
    """Validate that every question has an unambiguous answer grounded in the transcript."""
    turns = exercise.get("turns", [])
    for q in exercise.get("questions", []):
        idx = q.get("evidence_turn_index", 0)
        if not (0 <= idx < len(turns)):
            raise ValueError(f"Question {q.get('id')} has invalid evidence_turn_index {idx}")
        ev = q.get("evidence_sentence", "")
        if ev and ev not in turns[idx]["text"]:
            raise ValueError(f"Question {q.get('id')} evidence not found in turn {idx}")
        if not q.get("correct_answer"):
            raise ValueError(f"Question {q.get('id')} missing correct_answer")
    return exercise


def generate_exercise(
    education_level: str = "Undergraduate",
    subject: str = "Physics",
    scenario: str = "Group discussion",
    topic: str = "Newton's second law",
    difficulty: str = "Intermediate",
    duration: str = "Medium (60-90s)",
    language: str = "en",
) -> dict[str, Any]:
    """Generate and validate an academic listening exercise."""
    norm_topic = (topic or "").strip().lower()
    if (
        subject == "Physics"
        and scenario == "Group discussion"
        and education_level == "Undergraduate"
        and ("newton" in norm_topic or norm_topic == "")
    ):
        ex = _featured_newtons_second_law(difficulty=difficulty, duration=duration, language=language)
    elif subject == "Chemistry" and scenario == "Laboratory" and ("titration" in norm_topic or norm_topic == ""):
        ex = _featured_laboratory_titration(education_level=education_level, difficulty=difficulty, duration=duration, language=language)
    elif subject == "Computer Science" and scenario == "Lecture" and ("merge" in norm_topic or norm_topic == ""):
        ex = _featured_lecture_algorithms(education_level=education_level, difficulty=difficulty, duration=duration, language=language)
    else:
        ex = _generate_templated_exercise(
            education_level=education_level,
            subject=subject,
            scenario=scenario,
            topic=topic,
            difficulty=difficulty,
            duration=duration,
            language=language,
        )
    return validate_exercise(ex)
