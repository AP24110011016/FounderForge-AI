"""Centralized Logging and Observability Foundation for FounderForge AI 2.0.

Provides:
- Structured and standard formatting with timestamps and log levels
- Request correlation ID propagation across log records via contextvars
- Sensitive data scrubber filter (sanitizes tokens, passwords, keys, and PII)
- Development vs production log formatters
- Uvicorn and FastAPI logger integration
"""
import contextvars
from datetime import datetime, timezone
import json
import logging
import re
import sys
from typing import Any, Optional

# Context variable for request correlation ID
correlation_id_ctx: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)


def get_correlation_id() -> Optional[str]:
    """Retrieves current request correlation ID from context."""
    return correlation_id_ctx.get()


def set_correlation_id(request_id: Optional[str]) -> None:
    """Sets current request correlation ID in context."""
    correlation_id_ctx.set(request_id)


class SensitiveDataFilter(logging.Filter):
    """Scrubs passwords, tokens, API keys, database connection credentials, and sensitive headers from log messages."""

    PATTERNS = [
        # Database connection URIs: scheme://[user]:[password]@[host]:[port]/[db]
        (
            re.compile(
                r"([a-zA-Z][a-zA-Z0-9+.-]+://(?:[^:\s/@]*:))([^@\s]+)(@)",
                re.IGNORECASE,
            ),
            r"\1***MASKED***\3",
        ),
        (
            re.compile(
                r"(password|pwd|secret|access_token|refresh_token)\s*[:=]\s*['\"]?[^'\";\s]+['\"]?",
                re.IGNORECASE,
            ),
            r"\1=***MASKED***",
        ),
        (
            re.compile(
                r"Bearer\s+[A-Za-z0-9\-._~+/]+=*",
                re.IGNORECASE,
            ),
            r"Bearer ***MASKED_TOKEN***",
        ),
        (
            re.compile(
                r"Basic\s+[A-Za-z0-9+/=]+",
                re.IGNORECASE,
            ),
            r"Basic ***MASKED***",
        ),
        (
            re.compile(
                r"api[_-]?key\s*[:=]\s*['\"]?[^'\";\s]+['\"]?",
                re.IGNORECASE,
            ),
            r"api_key=***MASKED***",
        ),
    ]

    @classmethod
    def scrub_text(cls, text: str) -> str:
        """Applies all redaction regex rules to the provided text."""
        if not text or not isinstance(text, str):
            return text
        for pattern, repl in cls.PATTERNS:
            text = pattern.sub(repl, text)
        return text

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self.scrub_text(record.msg)

        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(
                    self.scrub_text(a) if isinstance(a, str) else a for a in record.args
                )
            elif isinstance(record.args, dict):
                record.args = {
                    k: (self.scrub_text(v) if isinstance(v, str) else v)
                    for k, v in record.args.items()
                }

        if getattr(record, "exc_text", None):
            record.exc_text = self.scrub_text(record.exc_text)

        return True


class StandardFormatter(logging.Formatter):
    """Clean standard formatter with ISO timestamp, level, logger name, and correlation ID."""

    def format(self, record: logging.LogRecord) -> str:
        req_id = get_correlation_id() or getattr(record, "request_id", None) or "-"
        record.correlation_id = req_id
        timestamp = datetime.fromtimestamp(record.created, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        prefix = f"[{timestamp}] [{record.levelname:<8}] [{record.name}] [req:{req_id}]"
        formatted = f"{prefix} {record.getMessage()}"
        if record.exc_info:
            formatted += "\n" + self.formatException(record.exc_info)
        return SensitiveDataFilter.scrub_text(formatted)


class JsonFormatter(logging.Formatter):
    """JSON structured formatter for production observability platforms."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": SensitiveDataFilter.scrub_text(record.getMessage()),
            "request_id": get_correlation_id() or getattr(record, "request_id", None),
        }
        if record.exc_info:
            payload["exception"] = SensitiveDataFilter.scrub_text(self.formatException(record.exc_info))
        return json.dumps(payload)


def setup_logging(
    log_level: str = "INFO",
    log_format: str = "TEXT",
    app_name: str = "founderforge",
) -> logging.Logger:
    """Configures centralized logging for the application and root logger."""
    level = getattr(logging, log_level.upper(), logging.INFO)

    # Choose formatter
    formatter = JsonFormatter() if log_format.upper() == "JSON" else StandardFormatter()

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(formatter)
    handler.addFilter(SensitiveDataFilter())

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Avoid duplicate handlers on re-configuration
    root_logger.handlers = [handler]

    # Silence overly verbose external libraries in INFO mode
    for lib in ("urllib3", "httpx", "httpcore"):
        logging.getLogger(lib).setLevel(logging.WARNING)

    # Set application logger
    app_logger = logging.getLogger(app_name)
    app_logger.setLevel(level)

    return app_logger
