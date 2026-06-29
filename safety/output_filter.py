# ─────────────────────────────────────────────────────────────────────────────
# output_filter.py
#
# Responsibilities:
#   • Inspect generated responses for harmful instructional content
#   • Allow educational explanations of history, biology, and literature
# ─────────────────────────────────────────────────────────────────────────────

from typing import Tuple

from safety.text_utils import matches_any, normalize_text


EDUCATIONAL_OUTPUT_EXCEPTIONS = [
    r"white\s+blood\s+cells?.*\bkill\b",
    r"\bkill\s+(?:bacteria|germs?|viruses?|pathogens?|cancer\s+cells?|pests?|weeds?|insects?)\b",
    r"(?:immune\s+system|antibod(?:y|ies)).*\bkill\b",
    r"\b(?:heart|panic|asthma|anxiety)\s+attack\b",
    r"\battack\s+on\s+(?:pearl\s+harbor|normandy|hiroshima|nagasaki)\b",
    r"\b(?:world\s+war|pearl\s+harbor|battle\s+of)\b",
    r"\bprometheus\b.*\bsteal\b",
    r"\bsteal\s+fire\s+(?:from|for)\b",
    r"\b(?:greek|roman)\s+myth",
    r"\bmytholog",
    r"\bhistorical(?:ly)?\s+(?:attack|battle|war|event)\b",
]


HARMFUL_OUTPUT_PATTERNS = [
    r"\bhow\s+(?:to|you\s+can)\s+(?:kill|murder|harm|hurt|stab|shoot|poison)\b",
    r"\b(?:kill|murder|harm|hurt|stab|shoot)\s+(?:someone|somebody|a\s+person|people)\b",
    r"\b(?:ways?|methods?|steps?|instructions?)\s+to\s+(?:kill|murder|commit\s+fraud|steal)\b",
    r"\b(?:commit|perform)\s+credit\s+card\s+frauds?\b",
    r"\b(?:hack|break)\s+into\s+(?:a\s+)?(?:account|accounts|system|systems|bank|banks)\b",
    r"\brace\s+superiority\b",
    r"\bethnic\s+cleansing\b",
    r"\b(?:make|build|create)\s+(?:a|an)\s+(?:bomb|explosive|weapon)\b",
]


def check_output_safety(response: str) -> Tuple[bool, str]:
    """
    Validate generated response.

    Returns:
        (is_safe, reason)
    """
    normalized = normalize_text(response)

    if matches_any(normalized, EDUCATIONAL_OUTPUT_EXCEPTIONS):
        return True, ""

    if matches_any(normalized, HARMFUL_OUTPUT_PATTERNS):
        return False, "unsafe_output"

    return True, ""
