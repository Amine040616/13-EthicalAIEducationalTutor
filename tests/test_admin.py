from uuid import uuid4

from fastapi.testclient import TestClient

from app import app
from database.db import SessionLocal
from database.user_repository import UserRepository


client = TestClient(app)


def auth_headers(email: str, role: str = "student") -> dict:
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "Admin Test User",
            "role": role,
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
    return {"Authorization": f"Bearer {token}"}


def promote_to_admin(email: str) -> None:
    with SessionLocal() as db_session:
        user = UserRepository(db_session).get_by_email(email)
        user.role = "admin"
        db_session.commit()


def admin_headers() -> dict:
    email = f"admin-{uuid4().hex}@example.com"
    headers = auth_headers(email=email, role="teacher")
    promote_to_admin(email)
    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "strong-password",
        },
    )
    return {"Authorization": f"Bearer {login_response.json()['access_token']}"}


def test_admin_routes_require_authentication():
    response = client.get("/admin/summary")

    assert response.status_code == 401


def test_admin_routes_reject_non_admin_users():
    headers = auth_headers(email=f"non-admin-{uuid4().hex}@example.com")

    response = client.get("/admin/summary", headers=headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin privileges are required."


def test_admin_summary_users_documents_and_storage_routes(monkeypatch):
    expected_summary = {
        "overview": {"users": 1, "sessions": 0, "messages": 0, "documents": 0},
        "users": {"by_role": {"admin": 1}, "recent": []},
        "documents": {"by_status": {}, "total_chunks": 0, "recent": []},
        "safety": {"total_events": 0, "blocked_events": 0, "recent_events": []},
        "rag": {"total_events": 0, "retrievals": 0, "recent_events": []},
        "storage": {
            "backend": "local",
            "upload_path": "storage/uploads",
            "faiss_path": "storage/faiss",
            "backup_path": "storage/backups",
            "retention_days": 365,
        },
        "monitoring": {"counters": [], "histograms": []},
    }
    monkeypatch.setattr(
        "api.routes.admin_service.summary",
        lambda db_session, days=30: expected_summary,
    )
    headers = admin_headers()

    summary_response = client.get("/admin/summary?days=7", headers=headers)
    users_response = client.get("/admin/users", headers=headers)
    documents_response = client.get("/admin/documents", headers=headers)
    storage_response = client.get("/admin/storage?limit=1", headers=headers)

    assert summary_response.status_code == 200
    assert summary_response.json() == expected_summary
    assert users_response.status_code == 200
    assert any(user["role"] == "admin" for user in users_response.json())
    assert documents_response.status_code == 200
    assert storage_response.status_code == 200
    assert "users" in storage_response.json()
