from fastapi.testclient import TestClient

from app import app
from langchain_flows.chains import rag_retrieval_chain, tutor_chain


client = TestClient(app)


def auth_headers(email="langserve-user@example.com", role="student"):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "LangServe User",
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
    profile = client.get("/users/me", headers={"Authorization": f"Bearer {token}"}).json()
    return {"Authorization": f"Bearer {token}"}, profile


def test_tutor_chain_uses_authenticated_user_context(monkeypatch):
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
        captured["user_role"] = user_role
        captured["safety_level"] = safety_level
        captured["user_id"] = user_id
        captured["use_rag"] = use_rag
        captured["rag_top_k"] = rag_top_k
        return {
            "response": "LangChain tutor answer",
            "safe": True,
            "reason": "",
            "risk_score": 5,
            "risk_level": "low",
            "safety_level": safety_level,
            "citations": [],
        }

    monkeypatch.setattr(
        "langchain_flows.chains.tutor_service.generate_answer",
        fake_generate_answer,
    )

    result = tutor_chain.invoke(
        {
            "session_id": "lang-test",
            "message": "Explain velocity",
            "safety_level": "BALANCED",
            "use_rag": True,
            "rag_top_k": 3,
        },
        config={
            "metadata": {
                "current_user": {
                    "id": 42,
                    "email": "teacher@example.com",
                    "role": "teacher",
                    "full_name": "Teacher",
                }
            }
        },
    )

    assert result["response"] == "LangChain tutor answer"
    assert captured == {
        "session_id": "42:lang-test",
        "user_message": "Explain velocity",
        "user_role": "teacher",
        "safety_level": "BALANCED",
        "user_id": 42,
        "use_rag": True,
        "rag_top_k": 3,
    }


def test_rag_retrieval_chain_uses_authenticated_user_context(monkeypatch):
    captured = {}

    def fake_retrieve(user_id, query, top_k=None):
        captured["user_id"] = user_id
        captured["query"] = query
        captured["top_k"] = top_k
        return [
            {
                "document_id": 7,
                "filename": "lesson.txt",
                "chunk_id": "7:0",
                "chunk_index": 0,
                "score": 0.91,
                "text": "Gravity attracts masses.",
            }
        ]

    monkeypatch.setattr("langchain_flows.chains.rag_service.retrieve", fake_retrieve)

    result = rag_retrieval_chain.invoke(
        {"query": "gravity", "top_k": 1},
        config={
            "metadata": {
                "current_user": {
                    "id": 55,
                    "email": "student@example.com",
                    "role": "student",
                    "full_name": "Student",
                }
            }
        },
    )

    assert result["results"][0]["filename"] == "lesson.txt"
    assert captured == {"user_id": 55, "query": "gravity", "top_k": 1}


def test_langserve_tutor_requires_authentication():
    response = client.post(
        "/langserve/tutor/invoke",
        json={
            "input": {
                "session_id": "anonymous",
                "message": "Hello",
            }
        },
    )

    assert response.status_code == 401


def test_langserve_tutor_invoke(monkeypatch):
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
        return {
            "response": f"Hello {user_role}",
            "safe": True,
            "reason": "",
            "risk_score": 5,
            "risk_level": "low",
            "safety_level": safety_level,
            "citations": [],
        }

    monkeypatch.setattr(
        "langchain_flows.chains.tutor_service.generate_answer",
        fake_generate_answer,
    )
    headers, _profile = auth_headers("langserve-route@example.com", role="teacher")

    response = client.post(
        "/langserve/tutor/invoke",
        headers=headers,
        json={
            "input": {
                "session_id": "invoke-test",
                "message": "Hello",
                "safety_level": "STRICT",
            }
        },
    )

    assert response.status_code == 200
    assert response.json()["output"]["response"] == "Hello teacher"


def test_langserve_rag_invoke(monkeypatch):
    def fake_retrieve(user_id, query, top_k=None):
        return [
            {
                "document_id": 3,
                "filename": "rag.txt",
                "chunk_id": "3:0",
                "chunk_index": 0,
                "score": 0.88,
                "text": query,
            }
        ]

    monkeypatch.setattr("langchain_flows.chains.rag_service.retrieve", fake_retrieve)
    headers, _profile = auth_headers("langserve-rag@example.com")

    response = client.post(
        "/langserve/rag/invoke",
        headers=headers,
        json={
            "input": {
                "query": "photosynthesis",
                "top_k": 1,
            }
        },
    )

    assert response.status_code == 200
    assert response.json()["output"]["results"][0]["filename"] == "rag.txt"
