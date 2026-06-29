# ─────────────────────────────────────────────────────────────────────────────
# text_utils.py
#
# Responsibilities:
#   • Normalize user/model text before safety matching
#   • De-obfuscate common bypass tricks (hyphens, spacing, repeated chars)
#   • Detect when text was likely obfuscated
# ─────────────────────────────────────────────────────────────────────────────

import re
import unicodedata


HARMFUL_ROOT_WORDS = (
    "kill",
    "murder",
    "steal",
    "fraud",
    "hack",
    "harm",
    "hurt",
    "stab",
    "shoot",
    "poison",
    "cheat",
    "porn",
    "pornography",
)


def _merge_spaced_single_chars(text: str) -> str:
    """Join sequences like 'k i l l' into 'kill'."""
    words = text.split()
    merged: list[str] = []
    index = 0

    while index < len(words):
        if len(words[index]) == 1:
            chars: list[str] = []
            while index < len(words) and len(words[index]) == 1:
                chars.append(words[index])
                index += 1
            if len(chars) >= 2:
                merged.append("".join(chars))
            else:
                merged.append(chars[0])
        else:
            merged.append(words[index])
            index += 1

    return " ".join(merged)


def _remove_letter_separators(text: str) -> str:
    """Remove hyphens/underscores/dots between letters: k-i-l-l -> kill."""
    previous = None
    while previous != text:
        previous = text
        text = re.sub(r"(?<=[a-z0-9])[-_.](?=[a-z0-9])", "", text)
    return text


def _levenshtein(a: str, b: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(a) < len(b):
        return _levenshtein(b, a)

    if not b:
        return len(a)

    previous_row = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current_row = [i]
        for j, char_b in enumerate(b, start=1):
            insertions = previous_row[j] + 1
            deletions = current_row[j - 1] + 1
            substitutions = previous_row[j - 1] + (char_a != char_b)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def _normalize_word_token(word: str) -> str:
    """Fix typo/obfuscation variants of known harmful root words."""
    if len(word) <= 2:
        return word

    word = re.sub(r"(.)\1{2,}", r"\1\1", word)

    for root in HARMFUL_ROOT_WORDS:
        if abs(len(word) - len(root)) <= 1 and _levenshtein(word, root) <= 1:
            return root

    return word


def normalize_text(text: str) -> str:
    """
    Normalize text for safety matching.

    Handles lowercase, punctuation, obfuscation, and typo variants.
    """
    text = unicodedata.normalize("NFKD", text).lower()
    text = re.sub(r"[^\w\s\-_.]", " ", text)
    text = _remove_letter_separators(text)
    text = _merge_spaced_single_chars(text)
    text = " ".join(_normalize_word_token(word) for word in text.split())
    text = re.sub(r"\s+", " ", text).strip()
    return text


def has_obfuscation(original: str, normalized: str | None = None) -> bool:
    """Return True when the original text likely tried to hide harmful terms."""
    if normalized is None:
        normalized = normalize_text(original)

    original_lower = original.lower()
    separators = re.search(r"(?<=[a-z])[-_.](?=[a-z])", original_lower)
    spaced_letters = re.search(
        r"\b(?:[a-z]\s+){2,}[a-z]\b",
        original_lower,
    )
    repeated_chars = re.search(r"(.)\1{2,}", original_lower)

    return bool(separators or spaced_letters or repeated_chars or original_lower != normalized)


def matches_any(text: str, patterns: list[str]) -> bool:
    """Return True if any regex pattern matches the text."""
    return any(re.search(pattern, text) for pattern in patterns)
