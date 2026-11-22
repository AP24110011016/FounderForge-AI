"""API routes for startup validation and multi-engine report generation."""
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import IdempotencyConflictError
from app.core.idempotency import idempotency_manager
from app.core.tasks import task_manager
from app.database import repositories as repo
from app.database.connection import SessionLocal, get_db
from app.models.entities import User
from app.schemas.schemas import ReportOut, TaskStatusOut
from app.services.report_generator import generate_report

router = APIRouter(prefix="/api/validation", tags=["validation"])


@router.post("/{idea_id}", response_model=ReportOut)
def validate_idea(
    idea_id: int,
    response: Response,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    force_regenerate: bool = Query(default=False),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Executes the full 9-stage validation analysis synchronously, with idempotency and duplicate protection."""
    idea = repo.get_idea(db, idea_id, user.id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    # 1. Idempotency Key Handling
    if idempotency_key:
        stat, cached_code, cached_body = idempotency_manager.check(user.id, idempotency_key)
        if stat == "IN_PROGRESS":
            raise IdempotencyConflictError(
                message="Report generation is already in progress with this idempotency key. Please wait."
            )
        if stat == "COMPLETED" and cached_body:
            response.headers["Idempotent-Replay"] = "true"
            response.status_code = cached_code or status.HTTP_200_OK
            return cached_body

        if not idempotency_manager.start(user.id, idempotency_key):
            raise IdempotencyConflictError()

    # 2. Rapid Double-Click Protection
    # If no idempotency key is provided and force_regenerate is False, check for reports created within 5 seconds
    if not idempotency_key and not force_regenerate:
        latest = repo.latest_report_for_idea(db, idea_id, user.id)
        if latest and latest.created_at:
            delta = (datetime.now(timezone.utc) - latest.created_at.replace(tzinfo=timezone.utc)).total_seconds()
            if 0 <= delta <= 5.0:
                response.headers["X-Dedup-Replay"] = "true"
                return latest

    # 3. Generate Report with Isolation and Atomic Persistence
    try:
        report_data = generate_report(idea.payload)
        saved_report = repo.create_report(db, idea, report_data)
        out_dict = ReportOut.model_validate(saved_report).model_dump(mode="json")

        if idempotency_key:
            idempotency_manager.complete(user.id, idempotency_key, status.HTTP_200_OK, out_dict)

        return saved_report
    except Exception:
        if idempotency_key:
            idempotency_manager.fail(user.id, idempotency_key)
        raise


@router.post("/{idea_id}/async", response_model=TaskStatusOut, status_code=status.HTTP_202_ACCEPTED)
def validate_idea_async(
    idea_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Enqueues report generation as an asynchronous background task."""
    idea = repo.get_idea(db, idea_id, user.id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    task = task_manager.create_task(user.id, task_type="report_generation")

    def _async_worker(target_idea_id: int, user_id: int, payload: dict):
        worker_db = SessionLocal()
        try:
            target_idea = repo.get_idea(worker_db, target_idea_id, user_id)
            if not target_idea:
                raise ValueError(f"Idea {target_idea_id} not found in worker thread")
            report_data = generate_report(payload)
            saved = repo.create_report(worker_db, target_idea, report_data)
            return {"report_id": saved.id, "idea_id": target_idea_id, "score": saved.overall_score}
        finally:
            worker_db.close()

    task_manager.run_in_background(task.task_id, _async_worker, idea.id, user.id, idea.payload)

    return TaskStatusOut(
        task_id=task.task_id,
        task_type=task.task_type,
        status="PENDING",
        created_at=task.created_at,
    )
