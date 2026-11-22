from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import repositories as repo
from app.database.connection import get_db
from app.schemas.schemas import IdeaIn, IdeaOut

router = APIRouter(prefix="/api/ideas", tags=["ideas"])


@router.post("", response_model=IdeaOut)
def create_idea(body: IdeaIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return repo.create_idea(db, user.id, body.model_dump())


@router.get("", response_model=list[IdeaOut])
def list_ideas(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return repo.list_ideas(db, user.id)


@router.get("/{idea_id}", response_model=IdeaOut)
def get_idea(idea_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    idea = repo.get_idea(db, idea_id, user.id)
    if not idea:
        raise HTTPException(404, "Idea not found.")
    return idea
