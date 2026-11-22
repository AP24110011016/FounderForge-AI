from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import repositories as repo
from app.database.connection import get_db
from app.schemas.schemas import ReportOut
from app.services.report_generator import generate_report

router = APIRouter(prefix="/api/validation", tags=["validation"])


@router.post("/{idea_id}", response_model=ReportOut)
def validate_idea(idea_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    idea = repo.get_idea(db, idea_id, user.id)
    if not idea:
        raise HTTPException(404, "Idea not found.")
    return repo.create_report(db, idea, generate_report(idea.payload))
