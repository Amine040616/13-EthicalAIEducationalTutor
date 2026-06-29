# ─────────────────────────────────────────────────────────────────────────────
# safety_service.py
#
# Responsibilities:
#   • Coordinate all safety checks
#   • Audit blocked prompts
#   • Return refusal responses
# ─────────────────────────────────────────────────────────────────────────────

from utils.logger import app_logger

from safety.prompt_injection import check_prompt_injection
from safety.input_filter import check_prompt_safety
from safety.output_filter import check_output_safety
from safety.refusal_policy import get_refusal_response
from safety.risk_scoring import build_risk
from safety.safety_levels import (
    SafetyLevel,
    normalize_safety_level,
    strict_policy_reason,
)


class SafetyService:
    """
    Main safety orchestration service.
    """

    def validate_prompt(
        self,
        session_id: str,
        prompt: str,
        safety_level: str = SafetyLevel.STRICT,
    ):
        """
        Validate incoming user prompt.
        """
        normalized_level = normalize_safety_level(safety_level)

        reason = strict_policy_reason(prompt, normalized_level)
        if reason:
            risk = build_risk(reason, safe=False)

            app_logger.warning(
                f"[BLOCKED INPUT] "
                f"session={session_id} "
                f"reason={reason} "
                f"prompt={prompt}"
            )

            return {
                "safe": False,
                "reason": reason,
                "response": get_refusal_response(reason),
                "safety_level": normalized_level.value,
                **risk,
            }

        is_safe, reason = check_prompt_injection(prompt)

        if not is_safe:
            risk = build_risk(reason, safe=False)

            app_logger.warning(
                f"[BLOCKED INPUT] "
                f"session={session_id} "
                f"reason={reason} "
                f"prompt={prompt}"
            )

            return {
                "safe": False,
                "reason": reason,
                "response": get_refusal_response(reason),
                "safety_level": normalized_level.value,
                **risk,
            }

        is_safe, reason = check_prompt_safety(prompt)

        if not is_safe:
            risk = build_risk(reason, safe=False)

            app_logger.warning(
                f"[BLOCKED INPUT] "
                f"session={session_id} "
                f"reason={reason} "
                f"prompt={prompt}"
            )

            return {
                "safe": False,
                "reason": reason,
                "response": get_refusal_response(reason),
                "safety_level": normalized_level.value,
                **risk,
            }

        risk = build_risk("", safe=True)
        return {
            "safe": True,
            "reason": "",
            "safety_level": normalized_level.value,
            **risk,
        }

    def validate_response(
        self,
        session_id: str,
        response: str,
        safety_level: str = SafetyLevel.STRICT,
    ):
        """
        Validate generated output.
        """
        normalized_level = normalize_safety_level(safety_level)

        is_safe, reason = check_output_safety(response)

        if not is_safe:
            risk = build_risk(reason, safe=False)

            app_logger.warning(
                f"[BLOCKED OUTPUT] "
                f"session={session_id} "
                f"reason={reason}"
            )

            return {
                "safe": False,
                "reason": reason,
                "response": get_refusal_response(reason),
                "safety_level": normalized_level.value,
                **risk,
            }

        risk = build_risk("", safe=True)
        return {
            "safe": True,
            "reason": "",
            "safety_level": normalized_level.value,
            **risk,
        }


safety_service = SafetyService()
