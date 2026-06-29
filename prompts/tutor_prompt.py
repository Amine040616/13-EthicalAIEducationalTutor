# ─────────────────────────────────────────────────────────────────────────────
# tutor_prompt.py
#
# Responsibilities:
#   • Load prompt templates from disk
#   • Centralize prompt management
#   • Prevent hardcoded prompts in services
#   • Support future prompt engineering changes
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Import dependencies ───────────────────────────────────────────────────

from pathlib import Path


# ── 2. Define prompt directory ───────────────────────────────────────────────

PROMPTS_DIRECTORY = Path("prompts")


# ── 3. Load system prompt ────────────────────────────────────────────────────

def load_system_prompt() -> str:
    """
    Load educational tutor system prompt.

    Returns:
        str: System prompt text
    """

    prompt_path = PROMPTS_DIRECTORY / "system_prompt.txt"

    return prompt_path.read_text(
        encoding="utf-8"
    )


# ── 4. Load refusal prompt ───────────────────────────────────────────────────

def load_refusal_prompt() -> str:
    """
    Load refusal prompt template.

    Returns:
        str: Refusal prompt text
    """

    prompt_path = PROMPTS_DIRECTORY / "refusal_prompt.txt"

    return prompt_path.read_text(
        encoding="utf-8"
    )