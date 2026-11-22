from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.routes._section import section
from app.database.connection import get_db

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("/{idea_id}")
def get_market(idea_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return section(db, idea_id, user.id, "market")
