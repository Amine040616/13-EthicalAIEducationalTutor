# ─────────────────────────────────────────────────────────────────────────────
# message_repository.py
#
# Responsibilities:
#   • Store and retrieve conversation messages
#   • Trim session history using configured limits
#   • Keep persistence details out of MemoryService
# ─────────────────────────────────────────────────────────────────────────────

from datetime import UTC, datetime

from sqlalchemy import delete, desc, select
from sqlalchemy.orm import Session

from config.settings import settings
from database.models import ConversationMessage
from database.session_repository import SessionRepository


class MessageRepository:
    """Repository for conversation messages."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session
        self.session_repository = SessionRepository(db_session)

    def list_by_session(self, session_id: str) -> list[dict]:
        messages = self.db_session.scalars(
            select(ConversationMessage)
            .where(ConversationMessage.session_id == session_id)
            .order_by(ConversationMessage.id.asc())
        ).all()

        return [
            {
                "role": message.role,
                "content": message.content,
                "timestamp": message.timestamp.isoformat(),
            }
            for message in messages
        ]

    def add(
        self,
        session_id: str,
        role: str,
        content: str,
    ) -> None:
        user_id = self._user_id_from_scoped_session(session_id)
        conversation_session = self.session_repository.get_or_create(
            session_id,
            user_id=user_id,
        )
        if role == "user" and conversation_session.title == "New chat":
            self.session_repository.rename(
                conversation_session,
                self._title_from_message(content),
            )
        message = ConversationMessage(
            session_id=session_id,
            conversation_session_id=conversation_session.id,
            role=role,
            content=content,
            timestamp=datetime.now(UTC),
        )
        self.db_session.add(message)
        self.db_session.flush()
        self.trim(session_id)
        self.db_session.commit()

    def clear(self, session_id: str) -> None:
        self.db_session.execute(
            delete(ConversationMessage).where(
                ConversationMessage.session_id == session_id,
            )
        )
        self.db_session.commit()

    def trim(self, session_id: str) -> None:
        keep_ids = self.db_session.scalars(
            select(ConversationMessage.id)
            .where(ConversationMessage.session_id == session_id)
            .order_by(desc(ConversationMessage.id))
            .limit(settings.MAX_HISTORY_MESSAGES)
        ).all()

        if not keep_ids:
            return

        self.db_session.execute(
            delete(ConversationMessage).where(
                ConversationMessage.session_id == session_id,
                ConversationMessage.id.not_in(keep_ids),
            )
        )

    def _user_id_from_scoped_session(self, session_id: str) -> int | None:
        prefix = session_id.split(":", 1)[0]
        if prefix.isdigit():
            return int(prefix)
        return None

    def _title_from_message(self, content: str) -> str:
        normalized = " ".join(content.split())
        if not normalized:
            return "New chat"
        return normalized[:48]
