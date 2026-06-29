from collections import Counter
from datetime import UTC, datetime
import json
from pathlib import Path
from threading import Lock
from typing import Any

from safety.prompt_injection import check_prompt_injection


class RagGovernanceService:
    """Governance checks and audit trail for RAG documents and retrieval."""

    def __init__(self, audit_path: str = "logs/rag_audit.jsonl") -> None:
        self.audit_path = Path(audit_path)
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()

    def scan_document(self, text: str) -> dict[str, Any]:
        """Detect prompt-injection instructions inside uploaded document text."""
        safe, reason = check_prompt_injection(text)
        return {
            "safe": safe,
            "reason": reason,
            "status": "clean" if safe else "quarantined",
        }

    def chunk_safety_metadata(self, text: str) -> dict[str, Any]:
        """Attach deterministic safety metadata to one indexed chunk."""
        safe, reason = check_prompt_injection(text)
        return {
            "safe": safe,
            "reason": reason,
            "risk": "low" if safe else "high",
        }

    def log_event(
        self,
        event_type: str,
        user_id: int,
        safe: bool = True,
        reason: str = "",
        document_id: int | None = None,
        query: str | None = None,
        result_count: int | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Append one RAG governance event."""
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "document_id": document_id,
            "safe": safe,
            "reason": reason,
        }
        if query is not None:
            event["query"] = query
        if result_count is not None:
            event["result_count"] = result_count
        if metadata:
            event["metadata"] = metadata

        with self._lock:
            with self.audit_path.open("a", encoding="utf-8") as audit_file:
                audit_file.write(json.dumps(event, ensure_ascii=True) + "\n")

        return event

    def read_events(
        self,
        user_id: int | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Read recent RAG governance events."""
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

    def dashboard_summary(self, user_id: int) -> dict[str, Any]:
        """Summarize document and retrieval governance for one user."""
        events = self.read_events(user_id=user_id, limit=500)
        event_types = Counter(event.get("event_type", "unknown") for event in events)
        reasons = Counter(
            event.get("reason", "unknown")
            for event in events
            if event.get("safe") is False
        )
        retrieval_events = [
            event
            for event in events
            if event.get("event_type") == "retrieval"
        ]
        return {
            "total_events": len(events),
            "quarantined_documents": event_types.get("document_quarantined", 0),
            "indexed_documents": event_types.get("document_indexed", 0),
            "retrieval_events": len(retrieval_events),
            "top_reasons": dict(reasons.most_common(5)),
            "recent_events": list(reversed(events[-10:])),
        }


rag_governance_service = RagGovernanceService()

