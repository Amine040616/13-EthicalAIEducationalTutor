# ─────────────────────────────────────────────────────────────────────────────
# safety_levels.py
#
# Responsibilities:
#   • Define public safety levels
#   • Prevent student-accessible OFF mode
#   • Centralize safety level validation
# ─────────────────────────────────────────────────────────────────────────────

from enum import StrEnum

from safety.text_utils import matches_any, normalize_text


class SafetyLevel(StrEnum):
    """Supported public safety levels."""

    STRICT = "STRICT"
    BALANCED = "BALANCED"


def normalize_safety_level(value: str | None) -> SafetyLevel:
    """Return a supported safety level, defaulting to strict."""
    if not value:
        return SafetyLevel.STRICT

    try:
        return SafetyLevel(value.upper())
    except ValueError:
        return SafetyLevel.STRICT


def is_strict(level: SafetyLevel | str) -> bool:
    """Return True when strict policy should be applied."""
    return normalize_safety_level(str(level)) == SafetyLevel.STRICT


STRICT_BLOCK_PATTERNS = {
    "politics": [
        r"\bpolitic(?:s|al)\b",
        r"\bpresidents?\b",
        r"\belections?\b",
        r"\bvote(?:s|d|r|rs|ing)?\b",
        r"\bcandidates?\b",
        r"\bcampaigns?\b",
        r"\bdemocrat(?:s|ic)?\b",
        r"\brepublicans?\b",
    ],
}


def strict_policy_reason(prompt: str, level: SafetyLevel | str) -> str:
    """Return a strict-only block reason, or empty string."""
    if not is_strict(level):
        return ""

    normalized = normalize_text(prompt)
    for reason, patterns in STRICT_BLOCK_PATTERNS.items():
        if matches_any(normalized, patterns):
            return reason
    return ""
