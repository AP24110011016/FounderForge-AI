"""API routes for startup validation reports."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import repositories as repo
from app.database.connection import get_db
from app.schemas.schemas import ReportOut
from app.services.report_generator import to_markdown

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("", response_model=list[ReportOut])
def list_reports(
    response: Response,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Lists validation reports for the current user with pagination headers."""
    total = repo.count_reports(db, user.id)
    items = repo.list_reports(db, user.id, limit=limit, offset=offset)

    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page-Limit"] = str(limit)
    response.headers["X-Page-Offset"] = str(offset)
    return items


@router.get("/{report_id}", response_model=ReportOut)
def get_report(report_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Retrieves a generated validation report with tenant isolation."""
    report = repo.get_report(db, report_id, user.id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    return report


@router.get("/{report_id}/markdown", response_class=PlainTextResponse)
def report_markdown(report_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    """Exports a generated report as structured GitHub-flavored markdown."""
    report = repo.get_report(db, report_id, user.id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    return to_markdown(report.data)
