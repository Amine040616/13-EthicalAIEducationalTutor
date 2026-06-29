from services.audit_service import AuditService
from services.groq_service import GroqService
from services.metrics_service import metrics_service


def test_metrics_endpoint_exposes_http_metrics():
    from fastapi.testclient import TestClient
    from app import app

    client = TestClient(app)
    metrics_service.reset()

    health_response = client.get("/health")
    metrics_response = client.get("/metrics")

    assert health_response.headers["X-Response-Time"]
    assert metrics_response.status_code == 200
    assert "edtut_http_requests_total" in metrics_response.text
    assert "edtut_http_request_duration_seconds_count" in metrics_response.text


def test_audit_service_records_safety_metrics(tmp_path):
    metrics_service.reset()
    audit_service = AuditService(str(tmp_path / "safety_audit.jsonl"))

    audit_service.log_event(
        session_id="s1",
        user_id=1,
        event_type="input",
        safe=False,
        reason="violence",
        safety_level="STRICT",
        risk_score=95,
        risk_level="critical",
        prompt="bad prompt",
    )

    rendered = metrics_service.render_prometheus()

    assert 'edtut_safety_events_total{event_type="input"' in rendered
    assert 'edtut_safety_blocked_total{reason="violence"' in rendered


def test_groq_service_records_token_and_cost_metrics(monkeypatch):
    metrics_service.reset()
    monkeypatch.setattr("services.groq_service.settings.GROQ_INPUT_COST_PER_1M_TOKENS", 1.0)
    monkeypatch.setattr("services.groq_service.settings.GROQ_OUTPUT_COST_PER_1M_TOKENS", 2.0)

    service = GroqService()
    service._record_llm_metrics(input_tokens=100, output_tokens=50)

    rendered = metrics_service.render_prometheus()

    assert "edtut_llm_requests_total" in rendered
    assert "edtut_llm_input_tokens_total" in rendered
    assert "edtut_llm_output_tokens_total" in rendered
    assert "edtut_llm_estimated_cost_usd_total" in rendered
