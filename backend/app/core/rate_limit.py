"""In-Memory Sliding Window Rate Limiter for FounderForge AI 2.0.

Provides brute-force and credential-stuffing protection on sensitive authentication
endpoints (login and register) with IP tracking and configurable time windows.

Note:
This implementation operates in-memory for single-instance/local deployments.
For multi-worker or distributed cluster deployments, Redis or an API gateway
(e.g., Cloudflare, Kong, Envoy) should be used as documented in docs/SECURITY_PHASE4_2.md.
"""
from collections import defaultdict, deque
from datetime import datetime, timezone
import logging
import threading
from typing import Optional

from fastapi import HTTPException, Request, status

logger = logging.getLogger("founderforge.security.ratelimit")


class InMemoryRateLimiter:
    """Thread-safe sliding-window in-memory rate limiter."""

    def __init__(self, max_requests: int = 5, window_seconds: int = 60, cleanup_interval: int = 300):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.cleanup_interval = cleanup_interval
        self._history: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()
        self._last_cleanup = datetime.now(timezone.utc).timestamp()

    def _cleanup_stale_records(self, now: float) -> None:
        """Removes IP history entries that have completely expired."""
        if now - self._last_cleanup < self.cleanup_interval:
            return
        self._last_cleanup = now
        stale_keys = []
        for key, timestamps in self._history.items():
            while timestamps and now - timestamps[0] > self.window_seconds:
                timestamps.popleft()
            if not timestamps:
                stale_keys.append(key)
        for key in stale_keys:
            del self._history[key]

    def check_rate_limit(self, identifier: str) -> tuple[bool, int]:
        """Checks if identifier has exceeded the limit.

        Returns (is_allowed, retry_after_seconds).
        """
        now = datetime.now(timezone.utc).timestamp()
        with self._lock:
            self._cleanup_stale_records(now)
            window_start = now - self.window_seconds
            queue = self._history[identifier]

            # Discard timestamps older than window
            while queue and queue[0] < window_start:
                queue.popleft()

            if len(queue) >= self.max_requests:
                oldest_in_window = queue[0]
                retry_after = max(1, int(oldest_in_window + self.window_seconds - now))
                return False, retry_after

            queue.append(now)
            return True, 0

    def reset(self, identifier: Optional[str] = None) -> None:
        """Resets rate limit records (useful for testing)."""
        with self._lock:
            if identifier:
                self._history.pop(identifier, None)
            else:
                self._history.clear()


# Pre-configured rate limiters
# Login limiter: 5 attempts per 60 seconds per IP
login_limiter = InMemoryRateLimiter(max_requests=5, window_seconds=60)

# Register limiter: 10 registrations per 60 seconds per IP
register_limiter = InMemoryRateLimiter(max_requests=10, window_seconds=60)


def extract_client_ip(request: Request) -> str:
    """Extracts client IP address safely, checking trusted forwarded headers if present."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take the first untrusted client IP
        client_ip = forwarded_for.split(",")[0].strip()
        if client_ip:
            return client_ip
    return request.client.host if request.client else "127.0.0.1"


def rate_limit_login(request: Request) -> None:
    """FastAPI dependency to rate-limit login attempts per client IP."""
    ip = extract_client_ip(request)
    allowed, retry_after = login_limiter.check_rate_limit(ip)
    if not allowed:
        logger.warning(f"Rate limit exceeded on /api/auth/login from IP: {ip}. Retry-After: {retry_after}s")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many login attempts. Please try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )


def rate_limit_register(request: Request) -> None:
    """FastAPI dependency to rate-limit registration attempts per client IP."""
    ip = extract_client_ip(request)
    allowed, retry_after = register_limiter.check_rate_limit(ip)
    if not allowed:
        logger.warning(f"Rate limit exceeded on /api/auth/register from IP: {ip}. Retry-After: {retry_after}s")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many registration attempts. Please try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )
