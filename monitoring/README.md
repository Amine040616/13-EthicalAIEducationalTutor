# Monitoring Foundation

EdTut AI exposes a Prometheus-compatible metrics endpoint at:

```text
GET /metrics
```

## Metrics

- `edtut_http_requests_total`: HTTP request count by method, path, and status.
- `edtut_http_request_duration_seconds_count`: Request timing sample count.
- `edtut_http_request_duration_seconds_sum`: Total request duration.
- `edtut_http_request_duration_seconds_avg`: Average request duration.
- `edtut_safety_events_total`: Safety event count by safe flag, reason, risk level, safety level, and event type.
- `edtut_safety_blocked_total`: Blocked safety event count by reason, risk level, and safety level.
- `edtut_llm_requests_total`: LLM request count by provider and model.
- `edtut_llm_input_tokens_total`: Input token count by provider and model.
- `edtut_llm_output_tokens_total`: Output token count by provider and model.
- `edtut_llm_estimated_cost_usd_total`: Estimated LLM cost in USD.
- `edtut_llm_errors_total`: LLM provider errors by provider and model.

## Prometheus Scrape Example

```yaml
scrape_configs:
  - job_name: edtut-ai
    metrics_path: /metrics
    static_configs:
      - targets:
          - 127.0.0.1:8000
```

## Cost Configuration

Cost metrics are hooks. Configure rates through `.env`:

```text
GROQ_INPUT_COST_PER_1M_TOKENS=0
GROQ_OUTPUT_COST_PER_1M_TOKENS=0
```

Use the current Groq pricing for your selected model before production demos that show cost estimates.
