"""Domain and Application Exceptions for FounderForge AI 2.0.

Provides a clean exception hierarchy for domain errors, database entity
lookups, input validation, and external service failures without leaking
internal stack traces or raw database errors to clients.
"""
from typing import Any, Optional


class FounderForgeException(Exception):
    """Base exception for all FounderForge application errors."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}

    def to_dict(self, request_id: Optional[str] = None) -> dict[str, Any]:
        """Serializes error to API response dictionary."""
        payload: dict[str, Any] = {
            "detail": self.message,
            "error_code": self.code,
        }
        if request_id:
            payload["request_id"] = request_id
        if self.details:
            payload["details"] = self.details
        return payload


class EntityNotFoundError(FounderForgeException):
    """Raised when a requested database entity or resource does not exist."""

    def __init__(self, message: str = "Resource not found", code: str = "NOT_FOUND", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=404, details=details)


class ValidationError(FounderForgeException):
    """Raised when business logic validation fails."""

    def __init__(self, message: str = "Validation failed", code: str = "VALIDATION_ERROR", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=422, details=details)


class AuthenticationError(FounderForgeException):
    """Raised when authentication credentials are missing, invalid, or expired."""

    def __init__(self, message: str = "Authentication failed", code: str = "AUTHENTICATION_REQUIRED", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=401, details=details)


class AuthorizationError(FounderForgeException):
    """Raised when a user lacks permission to access a specific resource."""

    def __init__(self, message: str = "Operation not permitted", code: str = "FORBIDDEN", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=403, details=details)


class ConflictError(FounderForgeException):
    """Raised when an operation conflicts with existing resource state."""

    def __init__(self, message: str = "Resource conflict", code: str = "CONFLICT", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=409, details=details)


class ExternalServiceError(FounderForgeException):
    """Raised when an upstream external API connector fails or is unreachable."""

    def __init__(self, message: str = "External service unavailable", code: str = "EXTERNAL_SERVICE_ERROR", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=502, details=details)


class ConfigurationError(FounderForgeException):
    """Raised when system or environment configuration is invalid."""

    def __init__(self, message: str = "Configuration error", code: str = "CONFIG_ERROR", details: Optional[dict[str, Any]] = None):
        super().__init__(message=message, code=code, status_code=500, details=details)
