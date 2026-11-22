"""Application Middlewares for FounderForge AI 2.0.

Provides:
- Request correlation ID extraction/generation (X-Request-ID)
- Contextvar correlation propagation for loggers and error responses
- Non-invasive HTTP request/response metrics logging
"""
import logging
import re
import time
from typing import Callable
import uuid

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import get_correlation_id, set_correlation_id

logger = logging.getLogger("founderforge.access")

# Safe request ID pattern: alphanumeric, hyphen, underscore; maximum length 64 chars
SAFE_REQUEST_ID_REGEX = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")


def is_valid_request_id(request_id: str | None) -> bool:
    """Validates request ID string to prevent header/log injection and unbounded lengths."""
    if not request_id or not isinstance(request_id, str):
        return False
    stripped = request_id.strip()
    return bool(SAFE_REQUEST_ID_REGEX.match(stripped))


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Ensures every incoming HTTP request has a validated unique correlation ID."""

    HEADER_NAME = "X-Request-ID"

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Extract from client headers
        raw_id = request.headers.get(self.HEADER_NAME) or request.headers.get("X-Correlation-ID")

        # Validate incoming ID against strict security pattern; generate safe UUID if invalid/missing
        if raw_id and is_valid_request_id(raw_id):
            request_id = raw_id.strip()
        else:
            request_id = str(uuid.uuid4())

        # Bind to request state and contextvar
        request.state.request_id = request_id
        set_correlation_id(request_id)

        try:
            response = await call_next(request)
            response.headers[self.HEADER_NAME] = request_id
            return response
        finally:
            set_correlation_id(None)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Injects defensive HTTP security response headers into all API responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        if "Content-Security-Policy" not in response.headers:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "img-src 'self' data: https:; "
                "style-src 'self' 'unsafe-inline'; "
                "script-src 'self' 'unsafe-inline'; "
                "frame-ancestors 'none';"
            )
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Logs HTTP request completion with method, path, status, and duration."""

    # Paths excluded from access logging to prevent noisy logs
    SILENT_PATHS = {"/health", "/api/health", "/ready", "/api/ready"}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.url.path in self.SILENT_PATHS:
            return await call_next(request)

        start_time = time.perf_counter()
        req_id = getattr(request.state, "request_id", None) or get_correlation_id() or "-"

        try:
            response = await call_next(request)
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            client_host = request.client.host if request.client else "unknown"
            logger.info(
                f"{request.method} {request.url.path} -> {response.status_code} ({elapsed_ms:.1f}ms) [client:{client_host}]"
            )
            return response
        except Exception:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                f"{request.method} {request.url.path} -> UNCAUGHT EXCEPTION ({elapsed_ms:.1f}ms)"
            )
            raise
