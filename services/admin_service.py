from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.settings import settings
from database.models import (
    ConversationMessage,
    ConversationSession,
    UploadedDocument,
    User,
)
from rag.governance import rag_governance_service
from rag.rag_service import rag_service
from services.audit_service import audit_service
from services.metrics_service import metrics_service


class AdminService:
    """Aggregate admin console data across users, documents, audits, and metrics."""

    def summary(
        self,
        db_session: Session,
        days: int = 30,
    ) -> dict[str, Any]:
        """Return platform-level admin metrics."""
        days = max(1, min(days, 180))
        since = datetime.now(UTC) - timedelta(days=days)
        users = self.list_users(db_session=db_session, limit=500)
        documents = self.list_documents(db_session=db_session, limit=1000)
        safety_events = audit_service.read_events(limit=2000)
        rag_events = rag_governance_service.read_events(limit=2000)
        recent_safety_events = [
            event
            for event in safety_events
            if self._parse_timestamp(event.get("timestamp")) >= since
        ]
        recent_rag_events = [
            event
            for event in rag_events
            if self._parse_timestamp(event.get("timestamp")) >= since
        ]

        return {
            "overview": {
                "users": len(users),
                "sessions": self._count(db_session, ConversationSession.id),
                "messages": self._count(db_session, ConversationMessage.id),
                "documents": len(documents),
                "indexed_documents": sum(1 for doc in documents if doc["status"] == "indexed"),
                "quarantined_documents": sum(1 for doc in documents if doc["status"] == "quarantined"),
                "blocked_safety_events": sum(
                    1 for event in recent_safety_events if event.get("safe") is False
                ),
            },
            "users": {
                "by_role": dict(Counter(user["role"] for user in users)),
                "recent": users[:10],
            },
            "documents": {
                "by_status": dict(Counter(doc["status"] for doc in documents)),
                "total_chunks": sum(doc["chunk_count"] for doc in documents),
                "recent": documents[:10],
            },
            "safety": {
                "total_events": len(recent_safety_events),
                "blocked_events": sum(
                    1 for event in recent_safety_events if event.get("safe") is False
                ),
                "recent_events": list(reversed(recent_safety_events[-10:])),
            },
            "rag": {
                "total_events": len(recent_rag_events),
                "retrievals": sum(
                    1 for event in recent_rag_events if event.get("event_type") == "retrieval"
                ),
                "recent_events": list(reversed(recent_rag_events[-10:])),
            },
            "storage": {
                "backend": settings.STORAGE_BACKEND,
                "upload_path": settings.UPLOAD_STORAGE_PATH,
                "faiss_path": settings.FAISS_INDEX_PATH,
                "backup_path": settings.STORAGE_BACKUP_PATH,
                "retention_days": settings.STORAGE_RETENTION_DAYS,
            },
            "monitoring": metrics_service.snapshot(),
        }

    def list_users(
        self,
        db_session: Session,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return admin-safe user rows."""
        rows = db_session.scalars(
            select(User)
            .order_by(User.created_at.desc())
            .limit(max(1, min(limit, 500)))
        ).all()
        return [
            {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
                "created_at": user.created_at,
            }
            for user in rows
        ]

    def list_documents(
        self,
        db_session: Session,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return user-owned document rows for admin review."""
        rows = db_session.execute(
            select(UploadedDocument, User.email)
            .join(User, User.id == UploadedDocument.user_id)
            .order_by(UploadedDocument.created_at.desc())
            .limit(max(1, min(limit, 1000)))
        ).all()
        return [
            {
                "document_id": document.id,
                "user_id": document.user_id,
                "user_email": email,
                "filename": document.filename,
                "content_type": document.content_type,
                "status": document.status,
                "chunk_count": document.chunk_count,
                "created_at": document.created_at,
            }
            for document, email in rows
        ]

    def storage_manifests(
        self,
        db_session: Session,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return user-scoped storage manifests for admin operations."""
        users = self.list_users(db_session=db_session, limit=limit)
        return [
            {
                "user": user,
                "manifest": rag_service.storage_manifest(
                    db_session=db_session,
                    user_id=user["id"],
                ),
            }
            for user in users
        ]

    def _count(self, db_session: Session, column) -> int:
        return int(db_session.scalar(select(func.count(column))) or 0)

    def _parse_timestamp(self, value: str | None) -> datetime:
        if not value:
            return datetime.min.replace(tzinfo=UTC)
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=UTC)
        return parsed.astimezone(UTC)


admin_service = AdminService()
