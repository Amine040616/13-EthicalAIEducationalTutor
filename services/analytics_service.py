from collections import Counter
from datetime import UTC, datetime, timedelta
import re
from typing import Any, Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.db import SessionLocal
from database.models import ConversationMessage, UploadedDocument
from services.audit_service import audit_service
from services.metrics_service import metrics_service
from rag.governance import rag_governance_service


class AnalyticsService:
    """Aggregate conversation, learning, safety, and usage analytics."""

    TOPIC_KEYWORDS: dict[str, set[str]] = {
        "math": {"algebra", "calculus", "equation", "geometry", "probability", "fraction"},
        "science": {"physics", "chemistry", "biology", "gravity", "atom", "energy", "photosynthesis"},
        "programming": {"python", "code", "function", "api", "database", "algorithm", "javascript"},
        "history": {"history", "war", "empire", "revolution", "president", "ancient"},
        "language": {"grammar", "essay", "writing", "vocabulary", "translation", "sentence"},
        "business": {"market", "finance", "strategy", "startup", "customer", "revenue"},
    }

    STOPWORDS = {
        "about", "after", "again", "answer", "because", "before", "could", "explain",
        "first", "from", "have", "hello", "help", "into", "learn", "like", "more",
        "please", "question", "should", "tell", "that", "their", "there", "these",
        "thing", "this", "what", "when", "where", "which", "with", "would", "your",
    }

    def __init__(
        self,
        session_factory: Callable[[], Session] = SessionLocal,
    ) -> None:
        self.session_factory = session_factory

    def dashboard_summary(
        self,
        user_id: int,
        days: int = 14,
    ) -> dict[str, Any]:
        """Return analytics dashboard data for one authenticated user."""
        days = max(1, min(days, 90))
        since = datetime.now(UTC) - timedelta(days=days)
        messages = self._messages_for_user(user_id=user_id, since=since)
        user_messages = [message for message in messages if message.role == "user"]
        assistant_messages = [message for message in messages if message.role == "assistant"]
        audit_events = audit_service.read_events(user_id=user_id, limit=1000)
        recent_audit_events = [
            event
            for event in audit_events
            if self._parse_timestamp(event.get("timestamp")) >= since
        ]

        return {
            "learning_metrics": self._learning_metrics(
                messages=messages,
                user_messages=user_messages,
                assistant_messages=assistant_messages,
                audit_events=recent_audit_events,
            ),
            "topic_tracking": self._topic_tracking(user_messages),
            "audit_dashboard": self._audit_dashboard(recent_audit_events),
            "usage_trends": self._usage_trends(messages, recent_audit_events, days),
        }

    def enterprise_summary(
        self,
        user_id: int,
        days: int = 30,
    ) -> dict[str, Any]:
        """Return enterprise analytics combining learning, RAG, documents, and cost."""
        days = max(1, min(days, 180))
        since = datetime.now(UTC) - timedelta(days=days)
        messages = self._messages_for_user(user_id=user_id, since=since)
        user_messages = [message for message in messages if message.role == "user"]
        audit_events = [
            event
            for event in audit_service.read_events(user_id=user_id, limit=2000)
            if self._parse_timestamp(event.get("timestamp")) >= since
        ]
        rag_events = [
            event
            for event in rag_governance_service.read_events(user_id=user_id, limit=2000)
            if self._parse_timestamp(event.get("timestamp")) >= since
        ]
        documents = self._documents_for_user(user_id=user_id)

        return {
            "overview": {
                "messages": len(messages),
                "questions": len(user_messages),
                "active_sessions": len({message.session_id for message in messages}),
                "documents": len(documents),
                "indexed_documents": sum(1 for document in documents if document.status == "indexed"),
                "quarantined_documents": sum(1 for document in documents if document.status == "quarantined"),
                "blocked_safety_events": sum(1 for event in audit_events if event.get("safe") is False),
            },
            "topic_trends": self._topic_trends(user_messages, days),
            "rag_usage": self._rag_usage(rag_events, days),
            "document_usage": self._document_usage(documents, rag_events),
            "cost_and_tokens": self._cost_and_tokens(),
            "exports": {
                "json": "/analytics/enterprise/export?format=json",
                "csv": "/analytics/enterprise/export?format=csv",
            },
        }

    def enterprise_export(
        self,
        user_id: int,
        days: int = 30,
        format: str = "json",
    ) -> str | dict[str, Any]:
        """Return enterprise analytics as JSON-compatible dict or CSV text."""
        summary = self.enterprise_summary(user_id=user_id, days=days)
        if format.lower() != "csv":
            return summary

        rows = ["section,metric,value"]
        for key, value in summary["overview"].items():
            rows.append(f"overview,{key},{value}")
        for item in summary["topic_trends"]:
            rows.append(f"topic_trends,{item['date']}:{item['topic']},{item['count']}")
        for item in summary["rag_usage"]["trends"]:
            rows.append(f"rag_usage,{item['date']}:retrievals,{item['retrievals']}")
            rows.append(f"rag_usage,{item['date']}:quarantined,{item['quarantined']}")
        for item in summary["document_usage"]["documents"]:
            rows.append(f"document_usage,{item['filename']}:chunks,{item['chunk_count']}")
            rows.append(f"document_usage,{item['filename']}:retrievals,{item['retrievals']}")
        for key, value in summary["cost_and_tokens"].items():
            if isinstance(value, (int, float, str)):
                rows.append(f"cost_and_tokens,{key},{value}")
        return "\n".join(rows) + "\n"

    def _messages_for_user(
        self,
        user_id: int,
        since: datetime,
    ) -> list[ConversationMessage]:
        session_prefix = f"{user_id}:%"
        with self.session_factory() as db_session:
            return list(
                db_session.scalars(
                    select(ConversationMessage)
                    .where(ConversationMessage.session_id.like(session_prefix))
                    .where(ConversationMessage.timestamp >= since)
                    .order_by(ConversationMessage.timestamp.asc())
                ).all()
            )

    def _documents_for_user(self, user_id: int) -> list[UploadedDocument]:
        with self.session_factory() as db_session:
            return list(
                db_session.scalars(
                    select(UploadedDocument)
                    .where(UploadedDocument.user_id == user_id)
                    .order_by(UploadedDocument.created_at.desc())
                ).all()
            )

    def _learning_metrics(
        self,
        messages: list[ConversationMessage],
        user_messages: list[ConversationMessage],
        assistant_messages: list[ConversationMessage],
        audit_events: list[dict[str, Any]],
    ) -> dict[str, Any]:
        sessions = {message.session_id for message in messages}
        blocked_count = sum(1 for event in audit_events if event.get("safe") is False)
        total_user_questions = len(user_messages)
        safe_question_count = max(0, total_user_questions - blocked_count)
        total_words = sum(len(message.content.split()) for message in user_messages)

        return {
            "active_sessions": len(sessions),
            "questions_asked": total_user_questions,
            "assistant_responses": len(assistant_messages),
            "safe_questions": safe_question_count,
            "blocked_questions": blocked_count,
            "average_question_words": round(total_words / total_user_questions, 1)
            if total_user_questions
            else 0,
        }

    def _topic_tracking(
        self,
        user_messages: list[ConversationMessage],
    ) -> dict[str, Any]:
        topic_counter: Counter[str] = Counter()
        keyword_counter: Counter[str] = Counter()

        for message in user_messages:
            tokens = self._tokens(message.content)
            matched_topics = self._classify_topics(tokens)
            if not matched_topics:
                matched_topics = ["general"]
            topic_counter.update(matched_topics)
            keyword_counter.update(
                token
                for token in tokens
                if token not in self.STOPWORDS and len(token) > 3
            )

        return {
            "top_topics": [
                {"topic": topic, "count": count}
                for topic, count in topic_counter.most_common(6)
            ],
            "top_keywords": [
                {"keyword": keyword, "count": count}
                for keyword, count in keyword_counter.most_common(10)
            ],
        }

    def _audit_dashboard(
        self,
        audit_events: list[dict[str, Any]],
    ) -> dict[str, Any]:
        blocked_events = [event for event in audit_events if event.get("safe") is False]
        risk_levels = Counter(event.get("risk_level", "low") for event in audit_events)
        block_reasons = Counter(event.get("reason", "unknown") for event in blocked_events)

        return {
            "total_events": len(audit_events),
            "blocked_events": len(blocked_events),
            "risk_levels": dict(risk_levels),
            "top_block_reasons": dict(block_reasons.most_common(5)),
            "recent_events": list(reversed(audit_events[-10:])),
        }

    def _usage_trends(
        self,
        messages: list[ConversationMessage],
        audit_events: list[dict[str, Any]],
        days: int,
    ) -> list[dict[str, Any]]:
        today = datetime.now(UTC).date()
        buckets: dict[str, dict[str, int]] = {}
        for offset in range(days - 1, -1, -1):
            bucket_date = today - timedelta(days=offset)
            buckets[bucket_date.isoformat()] = {
                "date": bucket_date.isoformat(),
                "messages": 0,
                "questions": 0,
                "blocked": 0,
            }

        for message in messages:
            key = self._ensure_aware(message.timestamp).date().isoformat()
            if key in buckets:
                buckets[key]["messages"] += 1
                if message.role == "user":
                    buckets[key]["questions"] += 1

        for event in audit_events:
            if event.get("safe") is True:
                continue
            key = self._parse_timestamp(event.get("timestamp")).date().isoformat()
            if key in buckets:
                buckets[key]["blocked"] += 1

        return list(buckets.values())

    def _topic_trends(
        self,
        user_messages: list[ConversationMessage],
        days: int,
    ) -> list[dict[str, Any]]:
        today = datetime.now(UTC).date()
        counters: dict[tuple[str, str], int] = {}
        for offset in range(days - 1, -1, -1):
            date_key = (today - timedelta(days=offset)).isoformat()
            counters[(date_key, "total")] = 0

        for message in user_messages:
            date_key = self._ensure_aware(message.timestamp).date().isoformat()
            topics = self._classify_topics(self._tokens(message.content)) or ["general"]
            for topic in topics:
                counters[(date_key, topic)] = counters.get((date_key, topic), 0) + 1
            counters[(date_key, "total")] = counters.get((date_key, "total"), 0) + 1

        return [
            {"date": date, "topic": topic, "count": count}
            for (date, topic), count in sorted(counters.items())
            if count > 0
        ]

    def _rag_usage(
        self,
        rag_events: list[dict[str, Any]],
        days: int,
    ) -> dict[str, Any]:
        today = datetime.now(UTC).date()
        buckets: dict[str, dict[str, int]] = {}
        for offset in range(days - 1, -1, -1):
            date_key = (today - timedelta(days=offset)).isoformat()
            buckets[date_key] = {
                "date": date_key,
                "retrievals": 0,
                "indexed": 0,
                "quarantined": 0,
            }

        for event in rag_events:
            date_key = self._parse_timestamp(event.get("timestamp")).date().isoformat()
            if date_key not in buckets:
                continue
            if event.get("event_type") == "retrieval":
                buckets[date_key]["retrievals"] += 1
            elif event.get("event_type") == "document_indexed":
                buckets[date_key]["indexed"] += 1
            elif event.get("event_type") == "document_quarantined":
                buckets[date_key]["quarantined"] += 1

        return {
            "retrievals": sum(1 for event in rag_events if event.get("event_type") == "retrieval"),
            "indexed": sum(1 for event in rag_events if event.get("event_type") == "document_indexed"),
            "quarantined": sum(1 for event in rag_events if event.get("event_type") == "document_quarantined"),
            "trends": list(buckets.values()),
        }

    def _document_usage(
        self,
        documents: list[UploadedDocument],
        rag_events: list[dict[str, Any]],
    ) -> dict[str, Any]:
        retrieval_counts: Counter[int] = Counter()
        for event in rag_events:
            if event.get("event_type") != "retrieval":
                continue
            for document_id in (event.get("metadata") or {}).get("document_ids", []):
                retrieval_counts[int(document_id)] += 1
        return {
            "documents": [
                {
                    "document_id": document.id,
                    "filename": document.filename,
                    "status": document.status,
                    "chunk_count": document.chunk_count,
                    "retrievals": retrieval_counts.get(document.id, 0),
                }
                for document in documents
            ],
            "status_counts": dict(Counter(document.status for document in documents)),
        }

    def _cost_and_tokens(self) -> dict[str, Any]:
        snapshot = metrics_service.snapshot()
        counters = snapshot["counters"]

        def total_counter(name: str) -> float:
            return sum(counter["value"] for counter in counters if counter["name"] == name)

        return {
            "llm_requests": total_counter("edtut_llm_requests_total"),
            "input_tokens": total_counter("edtut_llm_input_tokens_total"),
            "output_tokens": total_counter("edtut_llm_output_tokens_total"),
            "estimated_cost_usd": round(total_counter("edtut_llm_estimated_cost_usd_total"), 6),
            "raw_metrics": snapshot,
        }

    def _classify_topics(self, tokens: list[str]) -> list[str]:
        token_set = set(tokens)
        return [
            topic
            for topic, keywords in self.TOPIC_KEYWORDS.items()
            if token_set.intersection(keywords)
        ]

    def _tokens(self, text: str) -> list[str]:
        return re.findall(r"[a-zA-Z][a-zA-Z0-9_]+", text.lower())

    def _parse_timestamp(self, value: str | None) -> datetime:
        if not value:
            return datetime.min.replace(tzinfo=UTC)
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return self._ensure_aware(parsed)

    def _ensure_aware(self, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


analytics_service = AnalyticsService()
