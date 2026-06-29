# ─────────────────────────────────────────────────────────────────────────────
# audit_service.py
#
# Responsibilities:
#   • Write structured safety audit events to JSONL
#   • Read user-scoped safety dashboard metrics
#   • Keep dashboard aggregation independent from API routes
# ─────────────────────────────────────────────────────────────────────────────

from collections import Counter
from datetime import UTC, datetime
import json
from pathlib import Path
from threading import Lock
from typing import Any

from services.metrics_service import metrics_service


class AuditService:
    """
    JSONL-backed safety audit service.
    """

    def __init__(self, audit_path: str = "logs/safety_audit.jsonl") -> None:
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()

    def log_event(
        self,
        session_id: str,
        event_type: str,
        safe: bool,
        reason: str,
        safety_level: str,
        risk_score: int,
        risk_level: str,
        user_id: int | None = None,
        prompt: str | None = None,
    ) -> dict[str, Any]:
        """Append one safety event to JSONL."""
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "user_id": user_id,
            "session_id": session_id,
            "event_type": event_type,
            "safe": safe,
            "reason": reason,
            "safety_level": safety_level,
            "risk_score": risk_score,
            "risk_level": risk_level,
        }

        if prompt:
            event["prompt"] = prompt

        with self._lock:
            with self.audit_path.open("a", encoding="utf-8") as audit_file:
                audit_file.write(json.dumps(event, ensure_ascii=True) + "\n")

        metrics_service.increment(
            "edtut_safety_events_total",
            labels={
                "safe": safe,
                "reason": reason or "none",
                "risk_level": risk_level,
                "safety_level": safety_level,
                "event_type": event_type,
            },
        )
        if not safe:
            metrics_service.increment(
                "edtut_safety_blocked_total",
                labels={
                    "reason": reason or "unknown",
                    "risk_level": risk_level,
                    "safety_level": safety_level,
                },
            )

        return event

    def read_events(
        self,
        user_id: int | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Read recent audit events, optionally scoped to one user."""
        if not self.audit_path.exists():
            return []

        events: list[dict[str, Any]] = []
        with self.audit_path.open("r", encoding="utf-8") as audit_file:
            for line in audit_file:
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if user_id is not None and event.get("user_id") != user_id:
                    continue

                events.append(event)

        return events[-limit:]

    def dashboard_summary(
        self,
        user_id: int,
        current_safety_level: str,
    ) -> dict[str, Any]:
        """Return dashboard statistics for one user."""
        events = self.read_events(user_id=user_id, limit=500)
        safe_count = sum(1 for event in events if event.get("safe") is True)
        blocked_count = sum(1 for event in events if event.get("safe") is False)
        latest_risk_score = events[-1]["risk_score"] if events else 0
        latest_risk_level = events[-1]["risk_level"] if events else "low"
        reasons = Counter(
            event.get("reason", "unknown")
            for event in events
            if event.get("safe") is False
        )

        return {
            "safe_questions": safe_count,
            "blocked_questions": blocked_count,
            "current_safety_level": current_safety_level,
            "latest_risk_score": latest_risk_score,
            "latest_risk_level": latest_risk_level,
            "top_block_reasons": dict(reasons.most_common(5)),
            "recent_events": list(reversed(events[-10:])),
        }


audit_service = AuditService()
