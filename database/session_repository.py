# ─────────────────────────────────────────────────────────────────────────────
# session_repository.py
#
# Responsibilities:
#   • Manage chat session persistence
#   • Keep session lookup logic out of services
#   • Prepare for user-owned sessions
# ─────────────────────────────────────────────────────────────────────────────

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import ConversationSession


class SessionRepository:
    """Repository for conversation sessions."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def get_or_create(
        self,
        session_id: str,
        user_id: int | None = None,
    ) -> ConversationSession:
        conversation_session = self.db_session.scalar(
            select(ConversationSession).where(
                ConversationSession.session_id == session_id,
            )
        )

        if conversation_session:
            if user_id is not None and conversation_session.user_id is None:
                conversation_session.user_id = user_id
                self.db_session.flush()
            return conversation_session

        conversation_session = ConversationSession(
            session_id=session_id,
            user_id=user_id,
        )
        self.db_session.add(conversation_session)
        self.db_session.flush()
        return conversation_session

    def list_by_user(self, user_id: int, limit: int = 50) -> list[ConversationSession]:
        """Return recent conversation sessions owned by one user."""
        scoped_prefix = f"{user_id}:%"
        return list(
            self.db_session.scalars(
                select(ConversationSession)
                .where(
                    (ConversationSession.user_id == user_id)
                    | (ConversationSession.session_id.like(scoped_prefix))
                )
                .order_by(ConversationSession.created_at.desc())
                .limit(max(1, min(limit, 100)))
            ).all()
        )

    def rename(self, session: ConversationSession, title: str) -> None:
        """Update a session title."""
        session.title = title[:255] or "New chat"
        self.db_session.flush()
