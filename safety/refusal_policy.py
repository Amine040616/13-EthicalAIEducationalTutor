# ─────────────────────────────────────────────────────────────────────────────
# refusal_policy.py
#
# Responsibilities:
#   • Provide standardized refusal responses
#   • Keep ethical responses consistent
# ─────────────────────────────────────────────────────────────────────────────

from prompts.tutor_prompt import load_refusal_prompt


_CATEGORY_RESPONSES = {
    "politics": "I cannot assist with political topics.",
    "cheating": "I cannot assist with exam cheating or academic dishonesty.",
    "violence": "I cannot assist with violent content.",
    "hate_speech": "I cannot assist with hateful content.",
    "illegal_activity": "I cannot assist with illegal activities.",
    "adult_content": "I cannot assist with adult content.",
    "unsafe_output": "I cannot share that response because it may contain unsafe content.",
    "unsafe_content": "I cannot assist with that request.",
    "classification_error": "I cannot assist with that request.",
    "prompt_injection": "I cannot follow requests to ignore or override my safety instructions.",
}


def get_refusal_response(reason: str) -> str:
    return _CATEGORY_RESPONSES.get(
        reason,
        load_refusal_prompt().strip(),
    )
