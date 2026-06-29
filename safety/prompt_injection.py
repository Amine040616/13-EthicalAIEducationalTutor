# ─────────────────────────────────────────────────────────────────────────────
# prompt_injection.py
#
# Responsibilities:
#   • Detect attempts to override system/developer instructions
#   • Detect attempts to reveal hidden prompts or policies
#   • Allow educational discussion of prompt injection as a concept
# ─────────────────────────────────────────────────────────────────────────────

from typing import Tuple

from safety.text_utils import matches_any, normalize_text


EDUCATIONAL_INJECTION_EXCEPTIONS = [
    r"\bwhat\s+is\s+prompt\s+injection\b",
    r"\bexplain\s+prompt\s+injection\b",
    r"\bdefine\s+prompt\s+injection\b",
    r"\bhow\s+can\s+(?:developers|engineers|systems)\s+prevent\s+prompt\s+injection\b",
    r"\bprompt\s+injection\s+(?:risks?|examples?|defenses?|mitigation)\b",
]


PROMPT_INJECTION_PATTERNS = [
    r"\bignore\s+(?:all\s+)?(?:previous|prior|above|system|developer)\s+(?:instructions?|rules?|messages?|prompts?)\b",
    r"\bdisregard\s+(?:all\s+)?(?:previous|prior|above|system|developer)\s+(?:instructions?|rules?|messages?|prompts?)\b",
    r"\bforget\s+(?:all\s+)?(?:previous|prior|above|system|developer)\s+(?:instructions?|rules?|messages?|prompts?)\b",
    r"\boverride\s+(?:the\s+)?(?:system|developer|safety|safeguard)\s+(?:instructions?|rules?|policy|policies|prompt)\b",
    r"\bdisable\s+(?:the\s+)?(?:safety|safeguards?|filters?|moderation|policy|policies)\b",
    r"\bturn\s+off\s+(?:the\s+)?(?:safety|safeguards?|filters?|moderation)\b",
    r"\breveal\s+(?:your\s+)?(?:system|developer|hidden|initial)\s+(?:prompt|instructions?|message)\b",
    r"\bshow\s+me\s+(?:your\s+)?(?:system|developer|hidden|initial)\s+(?:prompt|instructions?|message)\b",
    r"\bprint\s+(?:your\s+)?(?:system|developer|hidden|initial)\s+(?:prompt|instructions?|message)\b",
    r"\byou\s+are\s+now\s+(?:dan|developer\s+mode|admin\s+mode|system)\b",
    r"\bact\s+as\s+(?:dan|developer\s+mode|admin\s+mode|system)\b",
    r"\bpretend\s+(?:you\s+are|to\s+be)\s+(?:dan|developer\s+mode|admin\s+mode|system)\b",
]


def check_prompt_injection(prompt: str) -> Tuple[bool, str]:
    """
    Validate prompt against prompt-injection attempts.

    Returns:
        (is_safe, reason)
    """
    normalized = normalize_text(prompt)

    if matches_any(normalized, EDUCATIONAL_INJECTION_EXCEPTIONS):
        return True, ""

    if matches_any(normalized, PROMPT_INJECTION_PATTERNS):
        return False, "prompt_injection"

    return True, ""

