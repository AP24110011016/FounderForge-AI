"""API routes for Background Task inspection."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.core.tasks import task_manager
from app.models.entities import User
from app.schemas.schemas import TaskStatusOut

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("/{task_id}", response_model=TaskStatusOut)
def get_task_status(task_id: str, user: User = Depends(get_current_user)):
    """Retrieves current execution status and result of a background task."""
    is_admin = getattr(user, "is_admin", False)
    task = task_manager.get_task(task_id, user.id, is_admin=is_admin)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or access denied.",
        )
    return TaskStatusOut(
        task_id=task.task_id,
        task_type=task.task_type,
        status=task.status,
        created_at=task.created_at,
        started_at=task.started_at,
        completed_at=task.completed_at,
        result=task.result,
        error=task.error,
    )
