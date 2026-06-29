# ─────────────────────────────────────────────────────────────────────────────
# dependencies.py
#
# Responsibilities:
#   • Centralize FastAPI dependency providers
#   • Expose database session dependencies
#   • Prepare for authenticated user dependencies
# ─────────────────────────────────────────────────────────────────────────────

from typing import Generator

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from database.db import get_db_session
from database.models import User
from database.user_repository import UserRepository
from services.auth_service import auth_service


def get_database_session() -> Generator[Session, None, None]:
    """Provide a request-scoped database session."""
    yield from get_db_session()


def get_current_user(
    authorization: str | None = Header(default=None),
    db_session: Session = Depends(get_database_session),
) -> User:
    """Resolve the authenticated user from a bearer access token."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
        )

    token = authorization.split(" ", 1)[1].strip()
    payload = auth_service.verify_token(token, expected_type="access")
    user_id = int(payload["sub"])

    user = UserRepository(db_session).get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists.",
        )

    return user


def get_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Require an authenticated administrator."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges are required.",
        )
    return current_user
