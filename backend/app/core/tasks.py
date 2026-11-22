"""Background Task Lifecycle Management for FounderForge AI 2.0.

Provides:
- In-process asynchronous task tracking for long-running operations (reports, analytics)
- Strict user ownership enforcement (cross-tenant task isolation)
- Thread pool execution without requiring heavy distributed brokers
- Status inspection (PENDING, RUNNING, COMPLETED, FAILED) and error tracking
- Bounded memory storage with automated eviction of historical tasks
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import logging
import threading
from typing import Any, Callable, Optional
import uuid

from app.core.exceptions import TaskQueueSaturatedError

logger = logging.getLogger("founderforge.tasks")


@dataclass
class BackgroundTask:
    task_id: str
    user_id: int
    task_type: str
    status: str  # "PENDING" | "RUNNING" | "COMPLETED" | "FAILED"
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Any] = None
    error: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class TaskManager:
    """Thread-safe in-process task coordinator with bounded queue and memory management."""

    def __init__(self, max_tasks: int = 1000, max_workers: int = 4, max_pending_queue: int = 50):
        self._tasks: dict[str, BackgroundTask] = {}
        self._lock = threading.Lock()
        self._max_tasks = max_tasks
        self._max_workers = max_workers
        self._max_pending_queue = max_pending_queue
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="ff_task_worker")

    def start(self) -> None:
        """Initializes or reactivates background task executor if shutdown."""
        with self._lock:
            if getattr(self._executor, "_shutdown", False):
                self._executor = ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix="ff_task_worker")

    def pending_count(self) -> int:
        """Returns the number of tasks currently in PENDING or RUNNING status."""
        with self._lock:
            return sum(1 for t in self._tasks.values() if t.status in ("PENDING", "RUNNING"))

    def evict_expired_tasks(self, ttl_seconds: int = 3600) -> int:
        """Evicts terminal (COMPLETED/FAILED) tasks older than ttl_seconds. Returns count of evicted tasks."""
        evicted = 0
        now = datetime.now(timezone.utc)
        with self._lock:
            to_remove = []
            for tid, t in self._tasks.items():
                if t.status in ("COMPLETED", "FAILED") and t.completed_at:
                    try:
                        completed_time = datetime.fromisoformat(t.completed_at)
                        if (now - completed_time).total_seconds() >= ttl_seconds:
                            to_remove.append(tid)
                    except Exception:
                        to_remove.append(tid)
            for tid in to_remove:
                del self._tasks[tid]
                evicted += 1
        if evicted:
            logger.info(f"Evicted {evicted} expired background tasks (TTL: {ttl_seconds}s)")
        return evicted

    def create_task(self, user_id: int, task_type: str = "report_generation") -> BackgroundTask:
        """Registers a new pending background task with bounded queue enforcement."""
        now_str = datetime.now(timezone.utc).isoformat()

        with self._lock:
            # Overload protection: check active queue depth
            active_pending = sum(1 for t in self._tasks.values() if t.status in ("PENDING", "RUNNING"))
            if active_pending >= self._max_pending_queue:
                raise TaskQueueSaturatedError(
                    f"Background task queue saturated ({active_pending} active tasks). Please retry shortly."
                )

            # Memory safety: Evict terminal tasks if total count exceeds capacity
            if len(self._tasks) >= self._max_tasks:
                # First try evicting terminal tasks older than 10 minutes
                terminal_ids = [tid for tid, t in self._tasks.items() if t.status in ("COMPLETED", "FAILED")]
                if terminal_ids:
                    del self._tasks[terminal_ids[0]]
                else:
                    oldest_id = next(iter(self._tasks))
                    del self._tasks[oldest_id]

            task_id = f"task_{uuid.uuid4().hex[:16]}"
            task = BackgroundTask(
                task_id=task_id,
                user_id=user_id,
                task_type=task_type,
                status="PENDING",
                created_at=now_str,
            )
            self._tasks[task_id] = task

        logger.info(f"Task created: {task_id} (type: {task_type}, user: {user_id})")
        return task

    def get_task(self, task_id: str, user_id: int, is_admin: bool = False) -> Optional[BackgroundTask]:
        """Retrieves task state with strict user ownership verification."""
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return None
            if not is_admin and task.user_id != user_id:
                return None  # Multi-tenant isolation: hide existence of other users' tasks
            return task

    def update_task(
        self,
        task_id: str,
        status: str,
        result: Optional[Any] = None,
        error: Optional[str] = None,
    ) -> None:
        """Updates task state, timestamps, and output."""
        now_str = datetime.now(timezone.utc).isoformat()
        with self._lock:
            task = self._tasks.get(task_id)
            if not task:
                return

            task.status = status
            if status == "RUNNING" and not task.started_at:
                task.started_at = now_str
            elif status in ("COMPLETED", "FAILED"):
                task.completed_at = now_str
                task.result = result
                task.error = error

        logger.info(f"Task {task_id} updated to status '{status}'")

    def run_in_background(
        self,
        task_id: str,
        target_fn: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Submits a callable to run inside the managed thread pool."""
        def _wrapper():
            self.update_task(task_id, "RUNNING")
            try:
                out = target_fn(*args, **kwargs)
                self.update_task(task_id, "COMPLETED", result=out)
            except Exception as e:
                logger.error(f"Background task {task_id} failed: {e}", exc_info=True)
                self.update_task(task_id, "FAILED", error=str(e))

        with self._lock:
            if getattr(self._executor, "_shutdown", False):
                self._executor = ThreadPoolExecutor(
                    max_workers=self._max_workers,
                    thread_name_prefix="ff_task_worker",
                )
            self._executor.submit(_wrapper)

    def shutdown(self, wait: bool = False) -> None:
        """Shuts down background worker pool."""
        self._executor.shutdown(wait=wait)


task_manager = TaskManager()
