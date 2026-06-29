# ─────────────────────────────────────────────────────────────────────────────
# user_repository.py
#
# Responsibilities:
#   • Encapsulate user persistence
#   • Prepare for JWT authentication
#   • Keep auth code independent from SQLAlchemy queries
# ─────────────────────────────────────────────────────────────────────────────

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import User


class UserRepository:
    """Repository for application users."""

    def __init__(self, db_session: Session) -> None:
        self.db_session = db_session

    def get_by_email(self, email: str) -> User | None:
        return self.db_session.scalar(
            select(User).where(User.email == email)
        )

    def get_by_id(self, user_id: int) -> User | None:
        return self.db_session.get(User, user_id)

    def create(
        self,
        email: str,
        hashed_password: str,
        full_name: str = "",
        role: str = "student",
    ) -> User:
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role=role,
        )
        self.db_session.add(user)
        self.db_session.commit()
        self.db_session.refresh(user)
        return user
