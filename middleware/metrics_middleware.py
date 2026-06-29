# ─────────────────────────────────────────────────────────────────────────────
# metrics_middleware.py
#
# Responsibilities:
#   • Measure request duration
#   • Count HTTP requests by method, path, and status code
#   • Add request timing headers for operational debugging
# ─────────────────────────────────────────────────────────────────────────────

from time import perf_counter

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from services.metrics_service import metrics_service


class MetricsMiddleware(BaseHTTPMiddleware):
    """Capture basic HTTP metrics for every request."""

    async def dispatch(self, request: Request, call_next) -> Response:
        started_at = perf_counter()
        response = await call_next(request)
        duration_seconds = perf_counter() - started_at

        labels = {
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
        }
        metrics_service.increment("edtut_http_requests_total", labels=labels)
        metrics_service.observe(
            "edtut_http_request_duration_seconds",
            duration_seconds,
            labels={
                "method": request.method,
                "path": request.url.path,
            },
        )
        response.headers["X-Response-Time"] = f"{duration_seconds:.6f}"
        return response

