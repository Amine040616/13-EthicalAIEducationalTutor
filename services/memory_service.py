# ─────────────────────────────────────────────────────────────────────────────
# memory_service.py
#
# Responsibilities:
#   • Manage persistent conversation memory
#   • Use repository-backed database persistence
#   • Retrieve conversation history
#   • Enforce history limits
#   • Isolate sessions
# ─────────────────────────────────────────────────────────────────────────────

from typing import Callable

from sqlalchemy.orm import Session

from database.db import SessionLocal, init_database
from database.message_repository import MessageRepository
from utils.logger import app_logger


class MemoryService:
    """
    Handles persistent conversation memory.
    """

    def __init__(
        self,
        session_factory: Callable[[], Session] = SessionLocal,
    ) -> None:
        self.session_factory = session_factory
        init_database()

    def get_history(self, session_id: str) -> list[dict]:
        """
        Retrieve conversation history.

        Args:
            session_id: Session identifier

        Returns:
            List of stored messages
        """

        with self.session_factory() as db_session:
            repository = MessageRepository(db_session)
            return repository.list_by_session(session_id)

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
    ) -> None:
        """
        Add a message to conversation memory.

        Args:
            session_id: Session identifier
            role: user | assistant | system
            content: Message text
        """

        with self.session_factory() as db_session:
            repository = MessageRepository(db_session)
            repository.add(session_id, role, content)

        app_logger.info(
            f"Message added to session [{session_id}]"
        )

    def clear_history(self, session_id: str) -> None:
        """
        Clear conversation history.

        Args:
            session_id: Session identifier
        """

        with self.session_factory() as db_session:
            repository = MessageRepository(db_session)
            repository.clear(session_id)

        app_logger.info(
            f"Session cleared [{session_id}]"
        )


memory_service = MemoryService()
