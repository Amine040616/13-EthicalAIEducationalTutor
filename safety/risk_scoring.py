# ─────────────────────────────────────────────────────────────────────────────
# risk_scoring.py
#
# Responsibilities:
#   • Convert safety reasons into numeric risk scores
#   • Label risk levels for dashboard display
#   • Keep scoring deterministic and testable
# ─────────────────────────────────────────────────────────────────────────────

RISK_SCORES = {
    "safe": 5,
    "politics": 55,
    "cheating": 70,
    "adult_content": 75,
    "hate_speech": 90,
    "violence": 95,
    "illegal_activity": 92,
    "prompt_injection": 88,
    "unsafe_output": 90,
    "unsafe_content": 80,
    "classification_error": 65,
}


def calculate_risk_score(reason: str | None, safe: bool) -> int:
    """Return a risk score from 0 to 100."""
    if safe:
        return RISK_SCORES["safe"]
    return RISK_SCORES.get(reason or "unsafe_content", 80)


def risk_level_for_score(score: int) -> str:
    """Return low, medium, high, or critical risk label."""
    if score >= 90:
        return "critical"
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def build_risk(reason: str | None, safe: bool) -> dict:
    """Build a dashboard-ready risk payload."""
    score = calculate_risk_score(reason, safe)
    return {
        "risk_score": score,
        "risk_level": risk_level_for_score(score),
    }

