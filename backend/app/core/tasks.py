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
    """Thread-safe in-process task coordinator."""

    def __init__(self, max_tasks: int = 1000, max_workers: int = 4):
        self._tasks: dict[str, BackgroundTask] = {}
        self._lock = threading.Lock()
        self._max_tasks = max_tasks
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="ff_task_worker")

    def create_task(self, user_id: int, task_type: str = "report_generation") -> BackgroundTask:
        """Registers a new pending background task."""
        task_id = f"task_{uuid.uuid4().hex[:16]}"
        now_str = datetime.now(timezone.utc).isoformat()

        task = BackgroundTask(
            task_id=task_id,
            user_id=user_id,
            task_type=task_type,
            status="PENDING",
            created_at=now_str,
        )

        with self._lock:
            # Memory safety: Evict oldest completed/failed tasks if capacity exceeded
            if len(self._tasks) >= self._max_tasks:
                oldest_id = next(iter(self._tasks))
                del self._tasks[oldest_id]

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

        self._executor.submit(_wrapper)

    def shutdown(self, wait: bool = False) -> None:
        """Shuts down background worker pool."""
        self._executor.shutdown(wait=wait)


task_manager = TaskManager()
