"""Base connector for external dataset ingestion and API access in FounderForge AI 2.0.

Provides:
- Resilient HTTP requests with timeouts and retries
- Intelligent disk-backed caching with configurable TTL
- Strict data provenance tracking
- Graceful offline fallback to verified local baseline snapshots
"""
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
import json
import logging
import os
from pathlib import Path
import random
import threading
import time
from typing import Any, Optional
import urllib.error
import urllib.request

from app.core.config import settings

logger = logging.getLogger(__name__)

CACHE_DIR = Path(__file__).resolve().parents[4] / "ml" / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Phase 4.5 Performance Optimization: Thread-Safe In-Memory L1 Cache
# Key: dataset_id -> (file_mtime, cached_at_monotonic, envelope_dict)
_CONNECTOR_L1_CACHE: dict[str, tuple[float, float, dict[str, Any]]] = {}
_CONNECTOR_L1_LOCK = threading.Lock()


def clear_connector_l1_cache() -> None:
    """Flushes the in-memory connector L1 cache."""
    with _CONNECTOR_L1_LOCK:
        _CONNECTOR_L1_CACHE.clear()


class BaseDatasetConnector(ABC):
    """Abstract base connector for external and structured datasets."""

    def __init__(
        self,
        dataset_id: str,
        name: str,
        organization: str,
        source_url: str,
        license_name: str,
        commercial_usage: str,
        cache_ttl_hours: int = 48,
    ):
        self.dataset_id = dataset_id
        self.name = name
        self.organization = organization
        self.source_url = source_url
        self.license_name = license_name
        self.commercial_usage = commercial_usage
        self.cache_ttl_seconds = cache_ttl_hours * 3600
        self.cache_file = CACHE_DIR / f"{self.dataset_id}.json"

    def _get_cached_envelope(self) -> Optional[dict[str, Any]]:
        """Retrieves cache envelope with timestamp, expiration status, and data using L1 in-memory + L2 disk."""
        if not self.cache_file.exists():
            with _CONNECTOR_L1_LOCK:
                self._invalidate_l1()
            return None

        try:
            current_mtime = os.path.getmtime(self.cache_file)
            with _CONNECTOR_L1_LOCK:
                cached_entry = _CONNECTOR_L1_CACHE.get(self.dataset_id)
                if cached_entry:
                    cached_mtime, _, cached_envelope = cached_entry
                    if cached_mtime == current_mtime:
                        # Fast path: Serve directly from memory without disk I/O or JSON deserialization
                        cached_at = datetime.fromisoformat(cached_envelope["cached_at"])
                        age = (datetime.now(timezone.utc) - cached_at).total_seconds()
                        cached_envelope["is_expired"] = age >= self.cache_ttl_seconds
                        return cached_envelope

            # Disk fallback (L2 read)
            payload = json.loads(self.cache_file.read_text(encoding="utf-8"))
            cached_at_str = payload.get("cached_at")
            if not cached_at_str:
                return None
            cached_at = datetime.fromisoformat(cached_at_str)
            age = (datetime.now(timezone.utc) - cached_at).total_seconds()
            is_expired = age >= self.cache_ttl_seconds
            expires_at = (cached_at + timedelta(seconds=self.cache_ttl_seconds)).isoformat()
            envelope = {
                "dataset_id": payload.get("dataset_id", self.dataset_id),
                "cached_at": cached_at_str,
                "expires_at": payload.get("expires_at", expires_at),
                "is_expired": is_expired,
                "data": payload.get("data"),
                "source_status": payload.get("source_status", "REFERENCE_BASELINE"),
            }
            with _CONNECTOR_L1_LOCK:
                _CONNECTOR_L1_CACHE[self.dataset_id] = (current_mtime, time.monotonic(), envelope)
            return envelope
        except Exception as e:
            logger.warning(f"Error reading cache envelope for {self.dataset_id}: {e}")
        return None

    def _invalidate_l1(self) -> None:
        """Removes connector entry from L1 memory cache."""
        _CONNECTOR_L1_CACHE.pop(self.dataset_id, None)

    def _get_cached_data(self) -> Optional[dict[str, Any]]:
        """Retrieves non-expired cached data if available."""
        envelope = self._get_cached_envelope()
        if envelope and not envelope["is_expired"]:
            return envelope["data"]
        return None

    def _save_cache(self, data: Any, source_status: str = "LIVE_RETRIEVED", ttl_hours: Optional[int] = None) -> None:
        """Saves data to disk cache with timestamps and source status, updating L1 memory cache atomically."""
        try:
            ttl_sec = (ttl_hours * 3600) if ttl_hours is not None else self.cache_ttl_seconds
            now = datetime.now(timezone.utc)
            expires_at = (now + timedelta(seconds=ttl_sec)).isoformat()
            payload = {
                "dataset_id": self.dataset_id,
                "cached_at": now.isoformat(),
                "expires_at": expires_at,
                "source_status": source_status,
                "data": data,
            }
            self.cache_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            current_mtime = os.path.getmtime(self.cache_file)
            envelope = {
                "dataset_id": self.dataset_id,
                "cached_at": payload["cached_at"],
                "expires_at": expires_at,
                "is_expired": False,
                "data": data,
                "source_status": source_status,
            }
            with _CONNECTOR_L1_LOCK:
                _CONNECTOR_L1_CACHE[self.dataset_id] = (current_mtime, time.monotonic(), envelope)
        except Exception as e:
            logger.warning(f"Error writing cache for {self.dataset_id}: {e}")

    def fetch_json(
        self,
        url: str,
        timeout: Optional[int] = None,
        retries: Optional[int] = None,
        backoff_factor: float = 0.4,
    ) -> Optional[Any]:
        """Performs HTTP GET with configurable timeout, bounded retries, jittered exponential backoff,
        and HTTP 429 Retry-After handling. Returns parsed JSON or None if unavailable.
        """
        eff_timeout = timeout if timeout is not None else getattr(settings, "CONNECTOR_TIMEOUT_SECONDS", 5)
        eff_retries = retries if retries is not None else getattr(settings, "CONNECTOR_MAX_RETRIES", 1)

        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "FounderForgeAI-IntelligenceEngine/2.0 (DecisionSupport/AuditEngine; contact@founderforge.ai)",
                "Accept": "application/json",
            },
        )
        for attempt in range(eff_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=eff_timeout) as resp:
                    if resp.status == 200:
                        raw = resp.read().decode("utf-8")
                        return json.loads(raw)
            except urllib.error.HTTPError as he:
                if he.code == 429:
                    retry_after_hdr = he.headers.get("Retry-After")
                    logger.warning(f"External API rate limited (HTTP 429) on {url}. Retry-After: {retry_after_hdr}")
                    if retry_after_hdr and attempt < eff_retries:
                        try:
                            retry_after = float(retry_after_hdr)
                            if 0 < retry_after <= 2.0:
                                time.sleep(retry_after + random.uniform(0.05, 0.15))
                                continue
                        except (ValueError, TypeError):
                            pass
                    break
                elif he.code in (401, 403):
                    logger.warning(f"External API auth/permission required (HTTP {he.code}) on {url}.")
                    break
                elif he.code >= 500 and attempt < eff_retries:
                    sleep_sec = backoff_factor * (2 ** attempt) + random.uniform(0.05, 0.2)
                    time.sleep(sleep_sec)
                    continue
                else:
                    logger.info(f"External API HTTP error {he.code} on {url}.")
                    break
            except (urllib.error.URLError, TimeoutError, ConnectionResetError) as e:
                if attempt < eff_retries:
                    sleep_sec = backoff_factor * (2 ** attempt) + random.uniform(0.05, 0.2)
                    time.sleep(sleep_sec)
                    continue
                logger.info(f"External API call to {url} timed out or offline: {e}. Graceful fallback engaged.")
                break
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                logger.warning(f"Malformed response payload from {url}: {e}")
                break
            except Exception as e:
                logger.warning(f"Unexpected error querying {url}: {e}")
                break
        return None

    def build_provenance(
        self,
        metric: str,
        value: Any,
        confidence: str = "High",
        methodology: str = "",
        status: str = "REFERENCE_BASELINE",
        data_period: str | None = None,
        cached: bool = False,
        expiration_timestamp: str | None = None,
    ) -> dict[str, Any]:
        """Creates an audit-ready provenance metadata dictionary."""
        return {
            "dataset_id": self.dataset_id,
            "dataset_name": self.name,
            "publisher": self.organization,
            "source_url": self.source_url,
            "license": self.license_name,
            "commercial_usage": self.commercial_usage,
            "metric": metric,
            "value": value,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "verification_status": status,
            "reliability_status": status,
            "data_period": data_period,
            "confidence": confidence,
            "methodology": methodology,
            "cached": cached,
            "expiration_timestamp": expiration_timestamp,
        }

    def annotate(
        self,
        data: dict[str, Any],
        status: str,
        limitations: str,
        data_period: str | int | None = None,
        cached: bool = False,
        expiration_timestamp: str | None = None,
    ) -> dict[str, Any]:
        """Attach machine-readable provenance without changing existing fields."""
        return {
            **data,
            "_provenance": self.build_provenance(
                metric="dataset_record",
                value="See normalized fields",
                confidence="High" if status in ("LIVE_RETRIEVED", "CACHED") else "Moderate",
                methodology="Normalized connector output",
                status=status,
                data_period=str(data_period) if data_period else None,
                cached=cached,
                expiration_timestamp=expiration_timestamp,
            ),
            "data_status": status,
            "verification_status": status,
            "reliability_status": status,
            "limitations": limitations,
            "cached": cached,
            "expiration_timestamp": expiration_timestamp,
        }

    @abstractmethod
    def fetch_data(self) -> dict[str, Any]:
        """Fetches and returns normalized dataset records."""
        pass
