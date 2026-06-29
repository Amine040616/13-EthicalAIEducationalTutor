from dataclasses import dataclass
from typing import Any

from config.settings import Settings, settings


@dataclass(frozen=True)
class ProductionCheck:
    """One production readiness check result."""

    name: str
    passed: bool
    severity: str
    message: str


def production_checks(config: Settings = settings) -> list[ProductionCheck]:
    """Return environment and security readiness checks."""
    checks = [
        ProductionCheck(
            name="jwt_secret",
            passed=config.JWT_SECRET_KEY != "change-me-in-production"
            and len(config.JWT_SECRET_KEY) >= 32,
            severity="critical",
            message="Token signing secret must be long and non-default.",
        ),
        ProductionCheck(
            name="cors_origins",
            passed="*" not in config.ALLOWED_ORIGINS,
            severity="critical",
            message="ALLOWED_ORIGINS must not contain wildcard origins.",
        ),
        ProductionCheck(
            name="trusted_hosts",
            passed=bool(config.ALLOWED_HOSTS) and "*" not in config.ALLOWED_HOSTS,
            severity="critical",
            message="ALLOWED_HOSTS must list explicit production hostnames.",
        ),
        ProductionCheck(
            name="semantic_safety",
            passed=config.ENABLE_SAFEGUARD is True,
            severity="critical",
            message="ENABLE_SAFEGUARD must remain enabled in production.",
        ),
        ProductionCheck(
            name="database_url",
            passed=not config.DATABASE_URL.startswith("sqlite:///"),
            severity="warning",
            message="Use PostgreSQL or another managed database in production.",
        ),
        ProductionCheck(
            name="request_size_limit",
            passed=config.MAX_REQUEST_BYTES <= 25_000_000,
            severity="warning",
            message="MAX_REQUEST_BYTES should stay bounded for public deployments.",
        ),
        ProductionCheck(
            name="storage_backend",
            passed=config.STORAGE_BACKEND == "local"
            and config.STORAGE_RETENTION_DAYS > 0,
            severity="warning",
            message="Storage backend and retention policy must be explicit.",
        ),
    ]
    return checks


def readiness_payload(config: Settings = settings) -> dict[str, Any]:
    """Return readiness details without exposing secrets."""
    checks = production_checks(config)
    failed = [check for check in checks if not check.passed]
    critical_failures = [check for check in failed if check.severity == "critical"]
    return {
        "status": "ready" if not critical_failures else "degraded",
        "environment": config.APP_ENV,
        "checks": [
            {
                "name": check.name,
                "passed": check.passed,
                "severity": check.severity,
                "message": check.message,
            }
            for check in checks
        ],
    }


def validate_startup_config(config: Settings = settings) -> None:
    """Fail fast when production starts with unsafe critical defaults."""
    if config.APP_ENV.lower() != "production" or not config.ENFORCE_PRODUCTION_CONFIG:
        return

    failed = [
        check
        for check in production_checks(config)
        if not check.passed and check.severity == "critical"
    ]
    if failed:
        details = "; ".join(f"{check.name}: {check.message}" for check in failed)
        raise RuntimeError(f"Production configuration check failed: {details}")
