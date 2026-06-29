from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_register_login_profile_and_refresh_flow():
    email = "auth-flow@example.com"
    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "Auth Flow",
            "role": "researcher",
        },
    )

    assert register_response.status_code in (200, 409)

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "strong-password",
        },
    )

    assert login_response.status_code == 200
    tokens = login_response.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    profile_response = client.get("/users/me", headers=headers)

    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == email
    assert profile_response.json()["role"] == "researcher"

    refresh_response = client.post(
        "/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )

    assert refresh_response.status_code == 200
    assert refresh_response.json()["access_token"]


def test_duplicate_registration_is_rejected():
    email = "duplicate@example.com"
    payload = {
        "email": email,
        "password": "strong-password",
        "full_name": "Duplicate",
        "role": "student",
    }

    client.post("/auth/register", json=payload)
    response = client.post("/auth/register", json=payload)

    assert response.status_code == 409


def test_invalid_login_is_rejected():
    response = client.post(
        "/auth/login",
        json={
            "email": "missing@example.com",
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401


def test_logout_requires_authentication():
    response = client.post("/auth/logout")

    assert response.status_code == 401
