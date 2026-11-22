"""Idempotency and Duplicate Request Protection for FounderForge AI 2.0.

Provides:
- User-scoped idempotency keys (prevents cross-tenant key hijacking)
- State machine tracking: IN_PROGRESS and COMPLETED states
- Safe replay of completed responses with custom headers
- Automatic TTL expiration and memory cleanup
- Protection against duplicate expensive report-generation operations
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import logging
import threading
import time
from typing import Any, Optional

from app.core.config import settings

logger = logging.getLogger("founderforge.idempotency")


@dataclass
class IdempotencyRecord:
    user_id: int
    key: str
    status: str  # "IN_PROGRESS" | "COMPLETED"
    status_code: int
    response_body: Any
    created_at: float
    expires_at: float


class IdempotencyManager:
    """Thread-safe in-memory store for idempotency tracking."""

    def __init__(self, default_ttl_seconds: int = 3600):
        self.default_ttl = default_ttl_seconds
        self._store: dict[str, IdempotencyRecord] = {}
        self._lock = threading.Lock()

    def _make_key(self, user_id: int, key: str) -> str:
        return f"{user_id}:{key.strip()}"

    def check(self, user_id: int, key: str) -> tuple[Optional[str], Optional[int], Any]:
        """Checks the state of an idempotency key.

        Returns: (status, status_code, response_body) or (None, None, None)
        """
        composite_key = self._make_key(user_id, key)
        now = time.time()

        with self._lock:
            record = self._store.get(composite_key)
            if not record:
                return None, None, None

            if now > record.expires_at:
                del self._store[composite_key]
                return None, None, None

            return record.status, record.status_code, record.response_body

    def start(self, user_id: int, key: str, ttl_seconds: Optional[int] = None) -> bool:
        """Atomically marks a key as IN_PROGRESS.

        Returns True if newly registered, False if already in progress or completed.
        """
        composite_key = self._make_key(user_id, key)
        ttl = ttl_seconds or getattr(settings, "IDEMPOTENCY_TTL_SECONDS", self.default_ttl)
        now = time.time()

        with self._lock:
            record = self._store.get(composite_key)
            if record and now <= record.expires_at:
                return False  # Already exists and not expired

            self._store[composite_key] = IdempotencyRecord(
                user_id=user_id,
                key=key,
                status="IN_PROGRESS",
                status_code=0,
                response_body=None,
                created_at=now,
                expires_at=now + ttl,
            )
            return True

    def complete(
        self,
        user_id: int,
        key: str,
        status_code: int,
        response_body: Any,
        ttl_seconds: Optional[int] = None,
    ) -> None:
        """Marks an in-progress key as COMPLETED with the response payload."""
        composite_key = self._make_key(user_id, key)
        ttl = ttl_seconds or getattr(settings, "IDEMPOTENCY_TTL_SECONDS", self.default_ttl)
        now = time.time()

        with self._lock:
            self._store[composite_key] = IdempotencyRecord(
                user_id=user_id,
                key=key,
                status="COMPLETED",
                status_code=status_code,
                response_body=response_body,
                created_at=now,
                expires_at=now + ttl,
            )
            logger.debug(f"Idempotent key marked COMPLETED: {composite_key}")

    def fail(self, user_id: int, key: str) -> None:
        """Removes an in-progress key on error so clients can safely retry."""
        composite_key = self._make_key(user_id, key)
        with self._lock:
            if composite_key in self._store and self._store[composite_key].status == "IN_PROGRESS":
                del self._store[composite_key]
                logger.debug(f"Idempotent in-progress key cleared on failure: {composite_key}")

    def clear(self) -> None:
        """Clears all records (used for test teardown)."""
        with self._lock:
            self._store.clear()


idempotency_manager = IdempotencyManager()
