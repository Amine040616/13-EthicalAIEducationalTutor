from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.db import Base
from services.memory_service import MemoryService


def build_memory_service(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'memory.sqlite3'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )
    return MemoryService(session_factory)


def test_memory_trims_to_configured_limit(monkeypatch, tmp_path):
    service = build_memory_service(tmp_path)
    session_id = "trim-test"
    monkeypatch.setattr("database.message_repository.settings.MAX_HISTORY_MESSAGES", 3)

    for index in range(5):
        service.add_message(session_id, "user", f"message {index}")

    history = service.get_history(session_id)

    assert [message["content"] for message in history] == [
        "message 2",
        "message 3",
        "message 4",
    ]


def test_clear_history_removes_session(tmp_path):
    service = build_memory_service(tmp_path)
    session_id = "clear-test"
    service.add_message(session_id, "user", "hello")

    service.clear_history(session_id)

    assert service.get_history(session_id) == []


def test_memory_persists_across_service_instances(tmp_path):
    service = build_memory_service(tmp_path)
    session_id = "persist-test"

    service.add_message(session_id, "user", "hello")

    second_service = MemoryService(service.session_factory)

    assert second_service.get_history(session_id)[0]["content"] == "hello"
