from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import repositories as repo
from app.database.connection import get_db
from app.schemas.schemas import ReportOut
from app.services.report_generator import to_markdown

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("", response_model=list[ReportOut])
def list_reports(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return repo.list_reports(db, user.id)


@router.get("/{report_id}", response_model=ReportOut)
def get_report(report_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    report = repo.get_report(db, report_id, user.id)
    if not report:
        raise HTTPException(404, "Report not found.")
    return report


@router.get("/{report_id}/markdown", response_class=PlainTextResponse)
def report_markdown(report_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    report = repo.get_report(db, report_id, user.id)
    if not report:
        raise HTTPException(404, "Report not found.")
    return to_markdown(report.data)
