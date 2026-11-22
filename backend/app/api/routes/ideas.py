"""API routes for startup idea submission and management."""
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import IdempotencyConflictError
from app.core.idempotency import idempotency_manager
from app.database import repositories as repo
from app.database.connection import get_db
from app.schemas.schemas import IdeaIn, IdeaOut

router = APIRouter(prefix="/api/ideas", tags=["ideas"])


@router.post("", response_model=IdeaOut)
def create_idea(
    body: IdeaIn,
    response: Response,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Creates a new startup idea intake submission with optional idempotency protection."""
    if idempotency_key:
        status_code, cached_code, cached_body = idempotency_manager.check(user.id, idempotency_key)
        if status_code == "IN_PROGRESS":
            raise IdempotencyConflictError()
        if status_code == "COMPLETED" and cached_body:
            response.headers["Idempotent-Replay"] = "true"
            response.status_code = cached_code or status.HTTP_200_OK
            return cached_body

        # Register key
        if not idempotency_manager.start(user.id, idempotency_key):
            raise IdempotencyConflictError()

    try:
        created = repo.create_idea(db, user.id, body.model_dump())
        idea_dict = IdeaOut.model_validate(created).model_dump(mode="json")
        if idempotency_key:
            idempotency_manager.complete(user.id, idempotency_key, status.HTTP_200_OK, idea_dict)
        return created
    except Exception:
        if idempotency_key:
            idempotency_manager.fail(user.id, idempotency_key)
        raise


@router.get("", response_model=list[IdeaOut])
def list_ideas(
    response: Response,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Lists ideas for the authenticated user with stable ordering and pagination headers."""
    total = repo.count_ideas(db, user.id)
    items = repo.list_ideas(db, user.id, limit=limit, offset=offset)

    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page-Limit"] = str(limit)
    response.headers["X-Page-Offset"] = str(offset)
    return items


@router.get("/{idea_id}", response_model=IdeaOut)
def get_idea(idea_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Retrieves a single startup idea with tenant isolation."""
    idea = repo.get_idea(db, idea_id, user.id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")
    return idea
