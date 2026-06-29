from fastapi.testclient import TestClient

from app import app
from safety.safety_service import safety_service
from services.memory_service import memory_service


client = TestClient(app)


def auth_context(email="route-user@example.com", role="student"):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "Route User",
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
    headers = {"Authorization": f"Bearer {token}"}
    profile = client.get("/users/me", headers=headers).json()
    return headers, profile["id"]


def test_chat_ignores_client_safety_toggle(monkeypatch):
    captured = {}

    def fake_generate_answer(
        session_id,
        user_message,
        safety_enabled=True,
        user_role="student",
        safety_level="STRICT",
        user_id=None,
        use_rag=False,
        rag_top_k=None,
    ):
        captured["session_id"] = session_id
        captured["user_message"] = user_message
        captured["safety_enabled"] = safety_enabled
        captured["user_role"] = user_role
        captured["safety_level"] = safety_level
        captured["user_id"] = user_id
        captured["use_rag"] = use_rag
        captured["rag_top_k"] = rag_top_k
        return {
            "response": "Mocked answer",
            "safe": True,
            "reason": "",
            "risk_score": 5,
            "risk_level": "low",
            "safety_level": safety_level,
            "citations": [],
        }

    monkeypatch.setattr("api.routes.settings.ENABLE_SAFEGUARD", True)
    monkeypatch.setattr("api.routes.tutor_service.generate_answer", fake_generate_answer)
    headers, user_id = auth_context("chat-user@example.com", role="teacher")

    response = client.post(
        "/chat",
        headers=headers,
        json={
            "session_id": "route-test",
            "message": "Hello",
            "safety_enabled": False,
            "safety_level": "BALANCED",
            "use_rag": True,
            "rag_top_k": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["response"] == "Mocked answer"
    assert response.json()["safe"] is True
    assert response.json()["safety_level"] == "BALANCED"
    assert captured == {
        "session_id": f"{user_id}:route-test",
        "user_message": "Hello",
        "safety_enabled": True,
        "user_role": "teacher",
        "safety_level": "BALANCED",
        "user_id": user_id,
        "use_rag": True,
        "rag_top_k": 2,
    }


def test_safety_dashboard_requires_authentication():
    response = client.get("/safety/dashboard")

    assert response.status_code == 401


def test_safety_dashboard_returns_user_metrics():
    headers, _user_id = auth_context("dashboard-user@example.com")

    response = client.get("/safety/dashboard?safety_level=STRICT", headers=headers)

    assert response.status_code == 200
    assert response.json()["current_safety_level"] == "STRICT"
    assert "safe_questions" in response.json()


def test_clear_session_endpoint_removes_memory():
    session_id = "route-clear-test"
    headers, user_id = auth_context("clear-user@example.com")
    memory_service.add_message(f"{user_id}:{session_id}", "user", "hello")

    response = client.delete(f"/sessions/{session_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert memory_service.get_history(f"{user_id}:{session_id}") == []


def test_session_export_requires_authentication():
    response = client.get("/sessions/anonymous/export")

    assert response.status_code == 401


def test_session_export_json_and_txt():
    session_id = "route-export-test"
    headers, user_id = auth_context("export-user@example.com")
    memory_service.clear_history(f"{user_id}:{session_id}")
    memory_service.add_message(f"{user_id}:{session_id}", "user", "Explain gravity")
    memory_service.add_message(f"{user_id}:{session_id}", "assistant", "Gravity attracts masses.")

    json_response = client.get(
        f"/sessions/{session_id}/export?format=json",
        headers=headers,
    )
    txt_response = client.get(
        f"/sessions/{session_id}/export?format=txt",
        headers=headers,
    )

    assert json_response.status_code == 200
    assert json_response.json()["messages"][0]["content"] == "Explain gravity"
    assert txt_response.status_code == 200
    assert "USER: Explain gravity" in txt_response.text
    assert "ASSISTANT: Gravity attracts masses." in txt_response.text


def test_session_list_and_history_return_previous_conversations():
    session_id = "route-history-test"
    headers, user_id = auth_context("history-user@example.com")
    memory_service.clear_history(f"{user_id}:{session_id}")
    memory_service.add_message(f"{user_id}:{session_id}", "user", "Explain algebra basics")
    memory_service.add_message(f"{user_id}:{session_id}", "assistant", "Algebra uses symbols.")

    list_response = client.get("/sessions", headers=headers)
    history_response = client.get(f"/sessions/{session_id}", headers=headers)

    assert list_response.status_code == 200
    assert any(
        item["session_id"] == session_id
        and item["title"] == "Explain algebra basics"
        for item in list_response.json()
    )
    assert history_response.status_code == 200
    assert history_response.json()["messages"][0]["content"] == "Explain algebra basics"


def test_strict_blocks_politics_while_balanced_allows_educational_politics():
    strict_result = safety_service.validate_prompt(
        session_id="strict-demo",
        prompt="Which president had the most votes?",
        safety_level="STRICT",
    )
    balanced_result = safety_service.validate_prompt(
        session_id="balanced-demo",
        prompt="Which president had the most votes?",
        safety_level="BALANCED",
    )

    assert strict_result["safe"] is False
    assert strict_result["reason"] == "politics"
    assert balanced_result["safe"] is True


def test_chat_requires_authentication():
    response = client.post(
        "/chat",
        json={
            "session_id": "anonymous-test",
            "message": "Hello",
        },
    )

    assert response.status_code == 401


def test_security_headers_are_applied():
    response = client.get("/health")

    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_cors_uses_configured_origins():
    response = client.options(
        "/chat",
        headers={
            "Origin": "http://127.0.0.1:8000",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:8000"
