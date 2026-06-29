# ─────────────────────────────────────────────────────────────────────────────
# app.py
#
# Responsibilities:
#   • Load environment variables
#   • Create FastAPI application
#   • Configure CORS
#   • Mount static files
#   • Serve frontend UI
#   • Register API routes
#   • Launch AI Tutor system
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Imports ───────────────────────────────────────────────────────────────

import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from dotenv import load_dotenv
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from api.routes import router as api_router

from config.settings import settings
from core.production import readiness_payload, validate_startup_config
from database.db import init_database
from langchain_flows.routes import register_langserve_routes
from middleware.metrics_middleware import MetricsMiddleware
from middleware.request_size import RequestSizeLimitMiddleware
from middleware.security_headers import SecurityHeadersMiddleware
from services.metrics_service import metrics_service
from utils.logger import app_logger
from utils.limiter import limiter


# ── 2. Load environment variables ────────────────────────────────────────────

load_dotenv()

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")


# ── 3. Create FastAPI app ────────────────────────────────────────────────────

app = FastAPI(
    title="Ethical AI Educational Tutor",
    description="LLM-based tutor with safety safeguards",
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
validate_startup_config()
init_database()


# ── 4. Configure CORS ────────────────────────────────────────────────────────

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(MetricsMiddleware)
app.add_middleware(RequestSizeLimitMiddleware)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 5. Mount API routes ──────────────────────────────────────────────────────

app.include_router(api_router)
register_langserve_routes(app)


# ── 6. Mount static files (frontend) ─────────────────────────────────────────

app.mount("/static", StaticFiles(directory="static"), name="static")


# ── 7. Frontend route ─────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    """
    Serve main chat UI.
    """

    app_logger.info("Frontend loaded")

    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


# ── 8. Health check ──────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """
    System health endpoint.
    """

    return {
        "status": "ok",
        "message": "Ethical AI Tutor is running"
    }


@app.get("/readiness")
def readiness():
    """
    Production readiness endpoint with non-secret configuration checks.
    """

    return readiness_payload()


@app.get("/metrics")
def metrics():
    """
    Prometheus-compatible metrics endpoint.
    """

    from fastapi.responses import PlainTextResponse

    return PlainTextResponse(
        metrics_service.render_prometheus(),
        media_type="text/plain; version=0.0.4",
    )
