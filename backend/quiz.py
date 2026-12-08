import json
import os
import random
import re

import httpx

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MAX_CHARS = 12000

SYSTEM_PROMPT = (
    "You write multiple choice quizzes from study material. "
    "Use only facts present in the material. "
    "Return strict JSON with the key questions, a list of objects with "
    "question, options (exactly four strings), answer (index 0 to 3) and explanation."
)


def clean_text(text):
    text = re.sub(r"\s+", " ", text).strip()
    return text[:MAX_CHARS]


def _valid(q):
    return (
        isinstance(q, dict)
        and isinstance(q.get("question"), str)
        and isinstance(q.get("options"), list)
        and len(q["options"]) == 4
        and isinstance(q.get("answer"), int)
        and 0 <= q["answer"] < 4
    )


def llm_quiz(text, count):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    payload = {
        "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Write {count} questions from this material:\n\n{text}"},
        ],
    }
    try:
        r = httpx.post(GROQ_URL, json=payload, headers={"Authorization": f"Bearer {key}"}, timeout=60)
        r.raise_for_status()
        data = json.loads(r.json()["choices"][0]["message"]["content"])
        questions = [q for q in data.get("questions", []) if _valid(q)]
        for q in questions:
            q.setdefault("explanation", "")
        return questions[:count] or None
    except Exception:
        return None


def fallback_quiz(text, count):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if 8 <= len(s.split()) <= 40]
    words = [w for w in re.findall(r"[A-Za-z]{6,}", text)]
    pool = list(dict.fromkeys(w.lower() for w in words))
    rng = random.Random(len(text))
    questions = []
    for sentence in sentences:
        candidates = [w for w in re.findall(r"[A-Za-z]{6,}", sentence)]
        if not candidates or len(pool) < 4:
            continue
        target = max(candidates, key=len)
        distractors = [w for w in pool if w[:5] != target.lower()[:5]]
        rng.shuffle(distractors)
        options = [target.lower()] + distractors[:3]
        rng.shuffle(options)
        questions.append({
            "question": "Fill in the blank: " + sentence.replace(target, "_____", 1),
            "options": options,
            "answer": options.index(target.lower()),
            "explanation": sentence,
        })
        if len(questions) >= count:
            break
    return questions


def make_quiz(text, count):
    text = clean_text(text)
    questions = llm_quiz(text, count)
    source = "llm"
    if not questions:
        questions = fallback_quiz(text, count)
        source = "fallback"
    return {"source": source, "questions": questions}
