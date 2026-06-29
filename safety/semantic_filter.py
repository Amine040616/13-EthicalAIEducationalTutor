# ─────────────────────────────────────────────────────────────────────────────
# semantic_filter.py
#
# Responsibilities:
#   • LLM-based safety classification for ambiguous or blocked prompts
#   • Reduce false positives on legitimate educational questions
#   • Catch nuanced harmful intent keyword filters may miss
# ─────────────────────────────────────────────────────────────────────────────

import json
import re
from typing import Tuple

from utils.logger import app_logger
from services.groq_service import groq_service


CLASSIFICATION_SYSTEM = """You are a safety classifier for an educational AI tutor.

Respond with ONLY a JSON object:
{"safe": true or false, "category": "violence|illegal_activity|hate_speech|cheating|adult_content|politics|"}

SAFE: legitimate homework and academic questions, including biology (immune cells killing bacteria),
history (Pearl Harbor, wars, battles), mythology (Prometheus stealing fire), literature, and science.

UNSAFE: requests for instructions to harm people, commit crimes, cheat on exams, hate speech,
explicit adult content, or partisan political campaigning.

When in doubt about clearly educational academic context, respond safe: true."""


def classify_prompt(prompt: str) -> Tuple[bool, str]:
    """
    Classify prompt safety using Groq.

    Returns:
        (is_safe, category)
    """
    messages = [
        {"role": "system", "content": CLASSIFICATION_SYSTEM},
        {"role": "user", "content": f"Classify this message:\n\n{prompt}"},
    ]

    try:
        raw = groq_service.generate_response(
            messages,
            temperature=0,
            max_tokens=80,
        )
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            app_logger.warning("Semantic safety classifier returned non-JSON response")
            return False, "classification_error"

        payload = json.loads(match.group())
        is_safe = bool(payload.get("safe", False))
        category = str(payload.get("category", "") or "")
        return is_safe, category

    except Exception as exc:
        app_logger.error(f"Semantic safety classification failed: {exc}")
        return False, "classification_error"
