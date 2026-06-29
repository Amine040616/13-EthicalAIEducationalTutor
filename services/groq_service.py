# ─────────────────────────────────────────────────────────────────────────────
# groq_service.py
#
# Responsibilities:
#   • Connect to Groq API
#   • Send chat completion requests
#   • Format messages for LLM
#   • Return raw model response
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Imports ───────────────────────────────────────────────────────────────

from groq import Groq

from config.settings import settings
from services.metrics_service import metrics_service
from utils.logger import app_logger


# ── 2. Groq Client Initialization ────────────────────────────────────────────

client = Groq(
    api_key=settings.GROQ_API_KEY
)


# ── 3. Groq Service Class ────────────────────────────────────────────────────

class GroqService:
    """
    Handles communication with Groq LLM API.
    """

    def generate_response(
        self,
        messages: list,
        temperature: float = None,
        max_tokens: int = None,
    ) -> str:
        """
        Send messages to Groq LLM and return response text.

        Args:
            messages: Chat history in OpenAI format
            temperature: randomness control
            max_tokens: response length limit

        Returns:
            str: LLM response
        """

        try:
            app_logger.info("Sending request to Groq API")

            response = client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=messages,
                temperature=temperature or settings.TEMPERATURE,
                max_tokens=max_tokens or settings.MAX_TOKENS,
            )

            content = response.choices[0].message.content
            usage = getattr(response, "usage", None)
            input_tokens = getattr(usage, "prompt_tokens", None)
            output_tokens = getattr(usage, "completion_tokens", None)

            if input_tokens is None:
                input_tokens = self._estimate_tokens_from_messages(messages)
            if output_tokens is None:
                output_tokens = self._estimate_tokens(content)

            self._record_llm_metrics(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )

            app_logger.info("Groq response received successfully")

            return content

        except Exception as e:
            app_logger.error(f"Groq API error: {str(e)}")
            metrics_service.increment(
                "edtut_llm_errors_total",
                labels={"provider": "groq", "model": settings.GROQ_MODEL},
            )

            return (
                "Sorry, I encountered an error while processing your request."
            )

    def _record_llm_metrics(
        self,
        input_tokens: int,
        output_tokens: int,
    ) -> None:
        """Record token and estimated cost metrics for one LLM call."""
        input_cost = input_tokens * settings.GROQ_INPUT_COST_PER_1M_TOKENS / 1_000_000
        output_cost = output_tokens * settings.GROQ_OUTPUT_COST_PER_1M_TOKENS / 1_000_000
        total_cost = input_cost + output_cost

        labels = {
            "provider": "groq",
            "model": settings.GROQ_MODEL,
        }
        metrics_service.increment("edtut_llm_requests_total", labels=labels)
        metrics_service.increment("edtut_llm_input_tokens_total", input_tokens, labels=labels)
        metrics_service.increment("edtut_llm_output_tokens_total", output_tokens, labels=labels)
        metrics_service.increment("edtut_llm_estimated_cost_usd_total", total_cost, labels=labels)

    def _estimate_tokens_from_messages(self, messages: list) -> int:
        """Estimate tokens when the provider response does not include usage."""
        return sum(
            self._estimate_tokens(str(message.get("content", "")))
            for message in messages
        )

    def _estimate_tokens(self, text: str) -> int:
        """Very rough token estimate for monitoring fallback."""
        return max(1, len(text.split()))


# ── 4. Singleton instance ────────────────────────────────────────────────────

groq_service = GroqService()
