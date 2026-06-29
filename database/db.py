# ─────────────────────────────────────────────────────────────────────────────
# db.py
#
# Responsibilities:
#   • Configure SQLAlchemy engine from environment
#   • Provide database session factory
#   • Initialize application tables
#   • Keep SQLite today and PostgreSQL readiness later
# ─────────────────────────────────────────────────────────────────────────────

from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config.settings import settings


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


def _connect_args() -> dict:
    if settings.DATABASE_URL.startswith("sqlite"):
        database_path = settings.DATABASE_URL.replace("sqlite:///", "", 1)
        if database_path and database_path != ":memory:":
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        return {"check_same_thread": False}
    return {}


engine = create_engine(
    settings.DATABASE_URL,
    connect_args=_connect_args(),
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def init_database() -> None:
    """Create database tables for configured models."""
    import database.models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_db_session() -> Generator[Session, None, None]:
    """Yield a database session for FastAPI dependencies."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

