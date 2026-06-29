import pytest
from fastapi.testclient import TestClient

from app import app
from config.settings import Settings, settings
from core.production import readiness_payload, validate_startup_config


client = TestClient(app)


def make_settings(**overrides):
    values = {
        "GROQ_API_KEY": "test-key",
        "JWT_SECRET_KEY": "x" * 40,
        "ALLOWED_ORIGINS": ["https://app.example.com"],
        "ALLOWED_HOSTS": ["app.example.com"],
        "DATABASE_URL": "postgresql://user:pass@example.com/db",
        "APP_ENV": "production",
    }
    values.update(overrides)
    return Settings(**values)


def test_production_config_fails_on_critical_defaults():
    config = make_settings(JWT_SECRET_KEY="change-me-in-production")

    with pytest.raises(RuntimeError) as exc:
        validate_startup_config(config)

    assert "jwt_secret" in str(exc.value)


def test_production_config_accepts_hardened_settings():
    config = make_settings()

    validate_startup_config(config)
    payload = readiness_payload(config)

    assert payload["status"] == "ready"
    assert all(
        check["passed"] or check["severity"] == "warning"
        for check in payload["checks"]
    )


def test_readiness_endpoint_returns_non_secret_checks():
    response = client.get("/readiness")

    assert response.status_code == 200
    data = response.json()
    assert data["environment"]
    assert "checks" in data
    assert "GROQ_API_KEY" not in response.text
    assert "JWT_SECRET_KEY" not in response.text


def test_security_headers_include_production_policies():
    response = client.get("/health")

    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Permissions-Policy"] == "camera=(), microphone=(), geolocation=()"


def test_request_size_limit_rejects_large_requests(monkeypatch):
    monkeypatch.setattr(settings, "MAX_REQUEST_BYTES", 20)

    response = client.post(
        "/auth/login",
        json={
            "email": "oversized@example.com",
            "password": "this-request-is-too-large",
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Request body is too large."


def test_allowed_hosts_parser_accepts_comma_separated_values():
    config = make_settings(ALLOWED_HOSTS="app.example.com,api.example.com")

    assert config.ALLOWED_HOSTS == ["app.example.com", "api.example.com"]
