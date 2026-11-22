"""Prometheus-Compatible Metrics and Operational Observability Registry for FounderForge AI 2.0.

Provides:
- In-process thread-safe metric counters, gauges, and latency summaries
- Standard Prometheus text format exposition (v0.0.4)
- Path normalization to strictly prevent high-cardinality label explosion
- Request latency, status code distribution (2xx, 4xx, 5xx), and error rates
- Database connectivity status, connector success/failure counters, and cache hits/misses
- Bounded memory footprint with zero external dependencies
"""
from collections import defaultdict
import os
import re
import threading
import time
from typing import Any, Optional

# Track process startup time for uptime calculation
_PROCESS_START_TIME = time.time()

# Path normalization regexes to avoid high-cardinality metric labels
_PATH_NORMALIZERS = [
    (re.compile(r"^/api/ideas/\d+$"), "/api/ideas/{id}"),
    (re.compile(r"^/api/ideas/\d+/validate$"), "/api/ideas/{id}/validate"),
    (re.compile(r"^/api/reports/\d+$"), "/api/reports/{id}"),
    (re.compile(r"^/api/reports/\d+/markdown$"), "/api/reports/{id}/markdown"),
    (re.compile(r"^/api/validation/\d+$"), "/api/validation/{id}"),
    (re.compile(r"^/api/validation/\d+/async$"), "/api/validation/{id}/async"),
    (re.compile(r"^/api/tasks/[a-zA-Z0-9_\-]+$"), "/api/tasks/{task_id}"),
    (re.compile(r"^/api/feedback/[a-zA-Z0-9_\-]+$"), "/api/feedback/{action}"),
]


def normalize_metric_path(path: str) -> str:
    """Normalizes dynamic path parameters into constant labels to prevent cardinality explosion."""
    for pattern, replacement in _PATH_NORMALIZERS:
        if pattern.match(path):
            return replacement
    # Truncate any unexpected path to 64 chars
    return path[:64]


class MetricsRegistry:
    """Thread-safe Prometheus-compatible metrics registry."""

    def __init__(self):
        self._lock = threading.Lock()
        # Counters: key -> count
        self._http_requests: dict[tuple[str, str, int], int] = defaultdict(int)
        self._http_request_durations: dict[tuple[str, str], list[float]] = defaultdict(list)
        self._connector_requests: dict[tuple[str, str], int] = defaultdict(int)
        self._connector_durations: dict[str, list[float]] = defaultdict(list)
        self._report_durations: list[float] = []
        self._cache_hits: dict[str, int] = defaultdict(int)
        self._cache_misses: dict[str, int] = defaultdict(int)
        self._db_status: int = 1  # 1 = healthy, 0 = unhealthy

    def record_http_request(self, method: str, path: str, status_code: int, duration_seconds: float) -> None:
        """Records an incoming HTTP request completion."""
        norm_path = normalize_metric_path(path)
        safe_method = method.upper()[:10]
        with self._lock:
            self._http_requests[(safe_method, norm_path, status_code)] += 1
            dur_list = self._http_request_durations[(safe_method, norm_path)]
            dur_list.append(duration_seconds)
            # Retain a bounded sliding window of 500 samples per endpoint for percentiles
            if len(dur_list) > 500:
                del dur_list[0:200]

    def record_connector_call(self, connector_name: str, status: str, duration_seconds: float) -> None:
        """Records an external connector invocation."""
        safe_name = connector_name.replace(" ", "_").lower()[:32]
        safe_status = status.upper()[:16]
        with self._lock:
            self._connector_requests[(safe_name, safe_status)] += 1
            d_list = self._connector_durations[safe_name]
            d_list.append(duration_seconds)
            if len(d_list) > 200:
                del d_list[0:100]

    def record_report_generation(self, duration_seconds: float) -> None:
        """Records full report generation pipeline duration."""
        with self._lock:
            self._report_durations.append(duration_seconds)
            if len(self._report_durations) > 200:
                del self._report_durations[0:100]

    def record_cache_hit(self, cache_name: str) -> None:
        """Increments cache hit counter."""
        safe_name = cache_name.lower()[:32]
        with self._lock:
            self._cache_hits[safe_name] += 1

    def record_cache_miss(self, cache_name: str) -> None:
        """Increments cache miss counter."""
        safe_name = cache_name.lower()[:32]
        with self._lock:
            self._cache_misses[safe_name] += 1

    def set_db_status(self, is_healthy: bool) -> None:
        """Updates database connectivity gauge."""
        with self._lock:
            self._db_status = 1 if is_healthy else 0

    def get_summary_stats(self) -> dict[str, Any]:
        """Returns in-memory snapshot for internal diagnostics."""
        with self._lock:
            total_requests = sum(self._http_requests.values())
            error_4xx = sum(cnt for (m, p, s), cnt in self._http_requests.items() if 400 <= s < 500)
            error_5xx = sum(cnt for (m, p, s), cnt in self._http_requests.items() if s >= 500)
            return {
                "total_requests": total_requests,
                "client_errors_4xx": error_4xx,
                "server_errors_5xx": error_5xx,
                "uptime_seconds": round(time.time() - _PROCESS_START_TIME, 2),
                "db_status": self._db_status,
                "cache_hits": dict(self._cache_hits),
                "cache_misses": dict(self._cache_misses),
            }

    def generate_prometheus_text(self) -> str:
        """Formats all registered metrics into Prometheus exposition format (version 0.0.4)."""
        lines: list[str] = [
            "# HELP founderforge_uptime_seconds Process uptime in seconds.",
            "# TYPE founderforge_uptime_seconds gauge",
            f"founderforge_uptime_seconds {time.time() - _PROCESS_START_TIME:.2f}",
            "",
            "# HELP founderforge_db_connectivity Database connectivity status (1 = ok, 0 = down).",
            "# TYPE founderforge_db_connectivity gauge",
            f"founderforge_db_connectivity {self._db_status}",
            "",
            "# HELP founderforge_http_requests_total Total HTTP requests handled.",
            "# TYPE founderforge_http_requests_total counter",
        ]

        with self._lock:
            # HTTP Requests Counter
            for (method, path, status), count in sorted(self._http_requests.items()):
                lines.append(
                    f'founderforge_http_requests_total{{method="{method}",path="{path}",status="{status}"}} {count}'
                )

            lines.append("")
            lines.append("# HELP founderforge_http_request_duration_seconds HTTP request latency summary in seconds.")
            lines.append("# TYPE founderforge_http_request_duration_seconds summary")
            for (method, path), durations in sorted(self._http_request_durations.items()):
                if durations:
                    count = len(durations)
                    total = sum(durations)
                    s_dur = sorted(durations)
                    p50 = s_dur[int(count * 0.50)]
                    p95 = s_dur[min(int(count * 0.95), count - 1)]
                    lines.append(
                        f'founderforge_http_request_duration_seconds{{method="{method}",path="{path}",quantile="0.5"}} {p50:.6f}'
                    )
                    lines.append(
                        f'founderforge_http_request_duration_seconds{{method="{method}",path="{path}",quantile="0.95"}} {p95:.6f}'
                    )
                    lines.append(
                        f'founderforge_http_request_duration_seconds_sum{{method="{method}",path="{path}"}} {total:.6f}'
                    )
                    lines.append(
                        f'founderforge_http_request_duration_seconds_count{{method="{method}",path="{path}"}} {count}'
                    )

            # Connector Requests
            lines.append("")
            lines.append("# HELP founderforge_connector_requests_total Total upstream dataset connector calls.")
            lines.append("# TYPE founderforge_connector_requests_total counter")
            for (connector, status), count in sorted(self._connector_requests.items()):
                lines.append(
                    f'founderforge_connector_requests_total{{connector="{connector}",status="{status}"}} {count}'
                )

            # Cache Metrics
            lines.append("")
            lines.append("# HELP founderforge_cache_hits_total In-memory and L1 cache hits.")
            lines.append("# TYPE founderforge_cache_hits_total counter")
            for cache_name, count in sorted(self._cache_hits.items()):
                lines.append(f'founderforge_cache_hits_total{{cache="{cache_name}"}} {count}')

            lines.append("")
            lines.append("# HELP founderforge_cache_misses_total In-memory and L1 cache misses.")
            lines.append("# TYPE founderforge_cache_misses_total counter")
            for cache_name, count in sorted(self._cache_misses.items()):
                lines.append(f'founderforge_cache_misses_total{{cache="{cache_name}"}} {count}')

            # Background Tasks Queue Depth
            from app.core.tasks import task_manager
            pending_tasks = task_manager.pending_count()
            lines.append("")
            lines.append("# HELP founderforge_background_tasks_pending Current active/pending background worker tasks.")
            lines.append("# TYPE founderforge_background_tasks_pending gauge")
            lines.append(f"founderforge_background_tasks_pending {pending_tasks}")

            # Report Generation Summary
            if self._report_durations:
                rcount = len(self._report_durations)
                rtotal = sum(self._report_durations)
                sr_dur = sorted(self._report_durations)
                lines.append("")
                lines.append("# HELP founderforge_report_generation_duration_seconds Full report generation duration.")
                lines.append("# TYPE founderforge_report_generation_duration_seconds summary")
                lines.append(
                    f'founderforge_report_generation_duration_seconds{{quantile="0.5"}} {sr_dur[int(rcount * 0.5)]:.6f}'
                )
                lines.append(
                    f'founderforge_report_generation_duration_seconds{{quantile="0.95"}} {sr_dur[min(int(rcount * 0.95), rcount - 1)]:.6f}'
                )
                lines.append(f"founderforge_report_generation_duration_seconds_sum {rtotal:.6f}")
                lines.append(f"founderforge_report_generation_duration_seconds_count {rcount}")

        lines.append("")
        return "\n".join(lines)


# Singleton metrics registry
metrics_registry = MetricsRegistry()
