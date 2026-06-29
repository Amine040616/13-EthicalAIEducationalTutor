# ─────────────────────────────────────────────────────────────────────────────
# logger.py
#
# Responsibilities:
#   • Configure application logging
#   • Create rotating log files
#   • Create safety audit logs
#   • Standardize logging across all services
#   • Improve debugging and observability
# ─────────────────────────────────────────────────────────────────────────────

# ── 1. Import dependencies ───────────────────────────────────────────────────

from pathlib import Path

from loguru import logger


# ── 2. Ensure logs directory exists ──────────────────────────────────────────

LOG_DIRECTORY = Path("logs")
LOG_DIRECTORY.mkdir(exist_ok=True)


# ── 3. Remove default logger configuration ───────────────────────────────────

logger.remove()


# ── 4. Console logger ────────────────────────────────────────────────────────
#       Useful during development.

logger.add(
    sink=lambda message: print(message, end=""),
    level="INFO",
    colorize=True,
)


# ── 5. Application log file ──────────────────────────────────────────────────

logger.add(
    "logs/application.log",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
    level="INFO",
    enqueue=True,
    backtrace=True,
    diagnose=False,
)


# ── 6. Blocked requests audit log ────────────────────────────────────────────
#       Used by the safety engine.
#
# Example:
#   Prompt blocked because:
#   - politics
#   - hate speech
#   - cheating

logger.add(
    "logs/blocked_requests.log",
    rotation="10 MB",
    retention="90 days",
    compression="zip",
    level="WARNING",
    enqueue=True,
)


# ── 7. Export logger instance ────────────────────────────────────────────────

app_logger = logger
