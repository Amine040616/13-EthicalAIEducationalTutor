from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import app
from database.db import Base
from database.models import ConversationMessage, UploadedDocument
from services.metrics_service import metrics_service
from services.analytics_service import AnalyticsService


client = TestClient(app)


def auth_context(email="analytics-user@example.com"):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "Analytics User",
            "role": "student",
        },
    )
    if response.status_code == 409:
        response = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": "strong-password",
            },
        )

    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    profile = client.get("/users/me", headers=headers).json()
    return headers, profile["id"]


def temp_session_factory():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


def add_message(session_factory, session_id, role, content):
    with session_factory() as db_session:
        db_session.add(
            ConversationMessage(
                session_id=session_id,
                role=role,
                content=content,
                timestamp=datetime.now(UTC),
            )
        )
        db_session.commit()


def add_document(session_factory, user_id, filename, status="indexed", chunk_count=2):
    with session_factory() as db_session:
        db_session.add(
            UploadedDocument(
                user_id=user_id,
                filename=filename,
                content_type="text/plain",
                storage_path=f"/tmp/{filename}",
                status=status,
                chunk_count=chunk_count,
            )
        )
        db_session.commit()


def test_analytics_service_tracks_topics_learning_and_usage(monkeypatch):
    session_factory = temp_session_factory()
    add_message(session_factory, "42:science", "user", "Explain gravity and physics")
    add_message(session_factory, "42:science", "assistant", "Gravity attracts masses.")
    add_message(session_factory, "42:code", "user", "Help with Python function code")
    add_message(session_factory, "999:other", "user", "Geometry question")

    monkeypatch.setattr(
        "services.analytics_service.audit_service.read_events",
        lambda user_id, limit=1000: [
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "user_id": user_id,
                "safe": False,
                "reason": "violence",
                "risk_level": "critical",
                "risk_score": 95,
            }
        ],
    )
    service = AnalyticsService(session_factory=session_factory)

    summary = service.dashboard_summary(user_id=42, days=7)

    assert summary["learning_metrics"]["questions_asked"] == 2
    assert summary["learning_metrics"]["assistant_responses"] == 1
    assert summary["learning_metrics"]["blocked_questions"] == 1
    assert summary["learning_metrics"]["active_sessions"] == 2
    assert {"topic": "science", "count": 1} in summary["topic_tracking"]["top_topics"]
    assert {"topic": "programming", "count": 1} in summary["topic_tracking"]["top_topics"]
    assert summary["audit_dashboard"]["blocked_events"] == 1
    assert summary["usage_trends"][-1]["questions"] == 2
    assert summary["usage_trends"][-1]["blocked"] == 1


def test_analytics_dashboard_requires_authentication():
    response = client.get("/analytics/dashboard")

    assert response.status_code == 401


def test_analytics_dashboard_route_returns_summary(monkeypatch):
    expected = {
        "learning_metrics": {"questions_asked": 3},
        "topic_tracking": {"top_topics": [{"topic": "math", "count": 2}]},
        "audit_dashboard": {"blocked_events": 1},
        "usage_trends": [{"date": "2026-06-28", "messages": 4, "questions": 3, "blocked": 1}],
    }
    monkeypatch.setattr(
        "api.routes.analytics_service.dashboard_summary",
        lambda user_id, days=14: expected,
    )
    headers, _user_id = auth_context("analytics-route@example.com")

    response = client.get("/analytics/dashboard?days=7", headers=headers)

    assert response.status_code == 200
    assert response.json() == expected


def test_enterprise_analytics_combines_topics_rag_documents_and_cost(monkeypatch):
    metrics_service.reset()
    metrics_service.increment("edtut_llm_requests_total", labels={"provider": "groq"})
    metrics_service.increment("edtut_llm_input_tokens_total", 120, labels={"provider": "groq"})
    metrics_service.increment("edtut_llm_output_tokens_total", 40, labels={"provider": "groq"})
    metrics_service.increment("edtut_llm_estimated_cost_usd_total", 0.0123, labels={"provider": "groq"})

    session_factory = temp_session_factory()
    add_message(session_factory, "42:science", "user", "Explain gravity and physics")
    add_message(session_factory, "42:science", "assistant", "Gravity attracts masses.")
    add_document(session_factory, 42, "gravity.txt", status="indexed", chunk_count=3)
    add_document(session_factory, 42, "unsafe.txt", status="quarantined", chunk_count=0)

    now = datetime.now(UTC).isoformat()
    monkeypatch.setattr(
        "services.analytics_service.audit_service.read_events",
        lambda user_id, limit=2000: [
            {"timestamp": now, "user_id": user_id, "safe": False, "reason": "violence"}
        ],
    )
    monkeypatch.setattr(
        "services.analytics_service.rag_governance_service.read_events",
        lambda user_id, limit=2000: [
            {
                "timestamp": now,
                "user_id": user_id,
                "event_type": "document_indexed",
                "safe": True,
                "document_id": 1,
            },
            {
                "timestamp": now,
                "user_id": user_id,
                "event_type": "retrieval",
                "safe": True,
                "metadata": {"document_ids": [1]},
            },
            {
                "timestamp": now,
                "user_id": user_id,
                "event_type": "document_quarantined",
                "safe": False,
                "reason": "prompt_injection",
                "document_id": 2,
            },
        ],
    )
    service = AnalyticsService(session_factory=session_factory)

    summary = service.enterprise_summary(user_id=42, days=7)

    assert summary["overview"]["documents"] == 2
    assert summary["overview"]["indexed_documents"] == 1
    assert summary["overview"]["quarantined_documents"] == 1
    assert summary["rag_usage"]["retrievals"] == 1
    assert summary["rag_usage"]["quarantined"] == 1
    assert summary["document_usage"]["documents"][0]["filename"] in {"gravity.txt", "unsafe.txt"}
    assert summary["cost_and_tokens"]["input_tokens"] == 120
    assert summary["cost_and_tokens"]["output_tokens"] == 40
    assert summary["cost_and_tokens"]["estimated_cost_usd"] == 0.0123

    csv_export = service.enterprise_export(user_id=42, days=7, format="csv")
    assert "section,metric,value" in csv_export
    assert "cost_and_tokens,input_tokens,120.0" in csv_export


def test_enterprise_analytics_routes(monkeypatch):
    expected = {
        "overview": {"documents": 2},
        "topic_trends": [{"date": "2026-06-28", "topic": "science", "count": 1}],
        "rag_usage": {"retrievals": 1, "trends": []},
        "document_usage": {"documents": [], "status_counts": {}},
        "cost_and_tokens": {
            "llm_requests": 1,
            "input_tokens": 10,
            "output_tokens": 5,
            "estimated_cost_usd": 0.01,
            "raw_metrics": {"counters": [], "histograms": []},
        },
        "exports": {
            "json": "/analytics/enterprise/export?format=json",
            "csv": "/analytics/enterprise/export?format=csv",
        },
    }
    monkeypatch.setattr(
        "api.routes.analytics_service.enterprise_summary",
        lambda user_id, days=30: expected,
    )
    monkeypatch.setattr(
        "api.routes.analytics_service.enterprise_export",
        lambda user_id, days=30, format="json": "section,metric,value\n" if format == "csv" else expected,
    )
    headers, _user_id = auth_context("enterprise-route@example.com")

    dashboard_response = client.get(
        "/analytics/enterprise/dashboard?days=30",
        headers=headers,
    )
    csv_response = client.get(
        "/analytics/enterprise/export?format=csv&days=30",
        headers=headers,
    )

    assert dashboard_response.status_code == 200
    assert dashboard_response.json() == expected
    assert csv_response.status_code == 200
    assert "text/csv" in csv_response.headers["content-type"]
    assert csv_response.text.startswith("section,metric,value")
