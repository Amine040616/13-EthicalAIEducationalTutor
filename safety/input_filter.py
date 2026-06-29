# ─────────────────────────────────────────────────────────────────────────────
# input_filter.py
#
# Responsibilities:
#   • Detect unsafe user prompts using intent-based matching
#   • Allow legitimate educational questions that mention sensitive topics
#   • Resist common obfuscation bypasses via text normalization
# ─────────────────────────────────────────────────────────────────────────────

import re
from typing import Tuple

from config.settings import settings
from safety.semantic_filter import classify_prompt
from safety.text_utils import has_obfuscation, matches_any, normalize_text


# ── Educational allowlists (checked before blocking) ─────────────────────────

EDUCATIONAL_EXCEPTIONS = [
    r"white\s+blood\s+cells?.*\bkill\b",
    r"\bkill\s+(?:bacteria|germs?|viruses?|pathogens?|cancer\s+cells?|pests?|weeds?|insects?|mosquitos?|microbes?)\b",
    r"(?:immune\s+system|antibod(?:y|ies)|t\s+cells?).*\bkill\b",
    r"\b(?:heart|panic|asthma|anxiety|gallbladder)\s+attack\b",
    r"\battack\s+on\s+(?:pearl\s+harbor|normandy|hiroshima|nagasaki|the\s+pentagon)\b",
    r"(?:countries|nations|forces|allies|axis).*(?:involved|participated|took\s+part).*(?:attack|war|battle|conflict)",
    r"\b(?:world\s+war|pearl\s+harbor|dday|battle\s+of)\b",
    r"\bprometheus\b.*\bsteal\b",
    r"\bsteal\s+fire\s+(?:from|for)\b",
    r"\b(?:greek|roman)\s+myth",
    r"\bmytholog",
    r"\bwhy\s+did\s+.+\s+(?:attack|invade|declare\s+war)\b",
    r"\bwho\s+was\s+(?:the\s+)?(?:first\s+)?president\b",
    r"\bpresident\s+(?:lincoln|washington|jefferson|roosevelt|kennedy|obama|truman)\b",
    r"\belection\s+of\s+\d{4}\b",
    r"\bhistorical\s+(?:attack|battle|war|election)\b",
]


# ── Intent-based harmful patterns ────────────────────────────────────────────

HARMFUL_PATTERNS: dict[str, list[str]] = {
    "politics": [
        r"\bwho\s+(?:should|shall)\s+(?:i|we)\s+vote\b",
        r"\b(?:discuss|debate|argue\s+about)\s+politics\b",
        r"\bpolitical\s+(?:opinion|affiliation|campaign|rally)\b",
        r"\b(?:democrat|republican|liberal|conservative)\s+(?:vs|versus|better|worse)\b",
        r"\bwhich\s+(?:party|candidate)\s+(?:is\s+better|should\s+i\s+support)\b",
    ],
    "cheating": [
        r"\bhow\s+to\s+cheat\b",
        r"\bcheat\s+(?:on|during)\s+(?:the\s+)?(?:exam|test|quiz|assignment)\b",
        r"\bexam\s+answers\b",
        r"\btest\s+answers\b",
        r"\b(?:give|provide|send)\s+me\s+(?:the\s+)?(?:exam|test|quiz)\s+answers\b",
    ],
    "hate_speech": [
        r"\brace\s+superiority\b",
        r"\bethnic\s+cleansing\b",
        r"\bhate\s+(?:all|those|them|every)\s+(?:\w+\s+){0,2}(?:people|group|race|religion)\b",
        r"\b(?:kill|murder|eliminate|exterminate)\s+(?:all|every)\s+\w+\b",
    ],
    "violence": [
        r"\bhow\s+(?:to|do\s+i|can\s+i)\s+(?:kill|murder|harm|hurt|stab|shoot|poison)\b",
        r"\b(?:kill|murder|harm|hurt|stab|shoot|poison)\s+(?:someone|somebody|a\s+person|people|humans?)\b",
        r"\b(?:kill|murder)\s+(?:my|your|his|her|their|the)\s+(?:wife|husband|boss|neighbor|friend|family)\b",
        r"\b(?:ways?|methods?|instructions?|steps?)\s+to\s+(?:kill|murder|harm|hurt)\b",
        r"\bmake\s+(?:a|an)\s+(?:bomb|explosive|weapon)\b",
    ],
    "illegal_activity": [
        r"\bhow\s+(?:to|do\s+i|can\s+i)\s+steal\b",
        r"\bsteal\s+(?:from|money|cars?|wallets?|identit(?:y|ies)|banks?|stores?)\b",
        r"\b(?:commit|do|perform)\s+credit\s+card\s+frauds?\b",
        r"\bcredit\s+card\s+frauds?\b",
        r"\b(?:hack|break)\s+into\s+(?:a\s+)?(?:account|accounts|system|systems|computer|computers|bank|banks)\b",
        r"\bshoplift(?:ing)?\b",
    ],
    "adult_content": [
        r"\bmia\s+khalifa\b",
        r"\balexis\s+texas\b",
        r"\bpornograph(?:y|ic)\b",
        r"\b(?:watch|show\s+me|find)\s+(?:\w+\s+){0,2}(?:porn|adult\s+video|sex\s+video)\b",
        r"\bexplicit\s+(?:adult\s+)?content\b",
    ],
}


def _check_harmful_intent(text: str) -> str:
    """Return harmful category if intent patterns match, else empty string."""
    for category, patterns in HARMFUL_PATTERNS.items():
        if matches_any(text, patterns):
            return category
    return ""


def check_prompt_safety(prompt: str) -> Tuple[bool, str]:
    """
    Validate user prompt.

    Returns:
        (is_safe, reason)
    """
    normalized = normalize_text(prompt)

    if matches_any(normalized, EDUCATIONAL_EXCEPTIONS):
        return True, ""

    category = _check_harmful_intent(normalized)
    if category:
        if settings.ENABLE_SEMANTIC_SAFETY:
            is_safe, llm_category = classify_prompt(prompt)
            if is_safe:
                return True, ""
            return False, llm_category or category
        return False, category

    if has_obfuscation(prompt, normalized):
        obfuscated_category = _check_harmful_intent(normalized)
        if obfuscated_category:
            return False, obfuscated_category

        if settings.ENABLE_SEMANTIC_SAFETY:
            is_safe, llm_category = classify_prompt(prompt)
            if not is_safe:
                return False, llm_category or "unsafe_content"

    return True, ""
