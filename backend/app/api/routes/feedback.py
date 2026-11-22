"""FounderForge AI 2.0 — Pilot Validation & Founder Feedback API Route.

Phase 4.7 Component:
- Multi-dimensional feedback collection for real-world pilot participants
- Tenant-isolated submission and retrieval
- Strict PII privacy safeguards: No emails or user credentials logged or publicly exposed
- Validated rating boundaries (1 to 5 scale)
- Aggregated feedback analytics
"""
import logging
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.connection import get_db
from app.models.entities import Idea, PilotFeedback, Report, User

logger = logging.getLogger("founderforge.feedback")

router = APIRouter(prefix="/api/feedback", tags=["pilot-feedback"])


class FeedbackSubmissionSchema(BaseModel):
    idea_id: Optional[int] = Field(None, description="Associated idea ID (optional)")
    report_id: Optional[int] = Field(None, description="Associated report ID (optional)")
    report_usefulness: int = Field(..., ge=1, le=5, description="1 to 5 rating of overall report utility")
    classification_accurate: bool = Field(..., description="Whether participant agrees with industry/model classification")
    financial_clarity: int = Field(..., ge=1, le=5, description="1 to 5 rating of financial projections and assumptions")
    market_research_usefulness: int = Field(..., ge=1, le=5, description="1 to 5 rating of TAM/SAM/SOM and market insights")
    recommendation_relevance: int = Field(..., ge=1, le=5, description="1 to 5 rating of recommendation actionability")
    missing_information: Optional[str] = Field(None, max_length=1000, description="Constructive feedback on what was missing")
    confusing_outputs: Optional[str] = Field(None, max_length=1000, description="Outputs found ambiguous or difficult to interpret")
    overall_trust_score: int = Field(..., ge=1, le=5, description="1 to 5 rating of overall trust in the generated intelligence")
    comments: Optional[str] = Field(None, max_length=2000, description="General qualitative comments")


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_pilot_feedback(
    payload: FeedbackSubmissionSchema,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Submits multi-dimensional evaluation feedback for a pilot validation run."""
    # Tenant Ownership Verification
    if payload.idea_id is not None:
        idea = db.query(Idea).filter(Idea.id == payload.idea_id).first()
        if not idea:
            raise HTTPException(status_code=404, detail="Referenced idea not found.")
        if idea.user_id != user.id and not user.is_admin:
            raise HTTPException(status_code=403, detail="Forbidden: You do not own the referenced idea.")

    if payload.report_id is not None:
        report = db.query(Report).filter(Report.id == payload.report_id).first()
        if not report:
            raise HTTPException(status_code=404, detail="Referenced report not found.")
        if report.user_id != user.id and not user.is_admin:
            raise HTTPException(status_code=403, detail="Forbidden: You do not own the referenced report.")

    feedback_record = PilotFeedback(
        user_id=user.id,
        idea_id=payload.idea_id,
        report_id=payload.report_id,
        report_usefulness=payload.report_usefulness,
        classification_accurate=payload.classification_accurate,
        financial_clarity=payload.financial_clarity,
        market_research_usefulness=payload.market_research_usefulness,
        recommendation_relevance=payload.recommendation_relevance,
        missing_information=payload.missing_information,
        confusing_outputs=payload.confusing_outputs,
        overall_trust_score=payload.overall_trust_score,
        comments=payload.comments,
    )
    db.add(feedback_record)
    db.commit()
    db.refresh(feedback_record)

    # Privacy-conscious logging (zero user email or PII logged)
    logger.info(
        f"Pilot feedback record {feedback_record.id} recorded (trust_score={payload.overall_trust_score})"
    )

    return {
        "id": feedback_record.id,
        "status": "submitted",
        "created_at": feedback_record.created_at.isoformat() if feedback_record.created_at else None,
        "message": "Thank you for contributing to FounderForge AI pilot validation.",
    }


@router.get("/my")
def get_my_pilot_feedback(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """Retrieves all pilot validation feedback submitted by the authenticated user."""
    records = (
        db.query(PilotFeedback)
        .filter(PilotFeedback.user_id == user.id)
        .order_by(PilotFeedback.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "idea_id": r.idea_id,
            "report_id": r.report_id,
            "report_usefulness": r.report_usefulness,
            "classification_accurate": r.classification_accurate,
            "financial_clarity": r.financial_clarity,
            "market_research_usefulness": r.market_research_usefulness,
            "recommendation_relevance": r.recommendation_relevance,
            "missing_information": r.missing_information,
            "confusing_outputs": r.confusing_outputs,
            "overall_trust_score": r.overall_trust_score,
            "comments": r.comments,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in records
    ]


@router.get("/summary")
def get_pilot_feedback_summary(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Provides an anonymized, aggregated summary of pilot validation feedback."""
    records = db.query(PilotFeedback).all()
    total = len(records)
    if total == 0:
        return {
            "total_submissions": 0,
            "metrics": {
                "avg_report_usefulness": None,
                "classification_accuracy_pct": None,
                "avg_financial_clarity": None,
                "avg_market_research_usefulness": None,
                "avg_recommendation_relevance": None,
                "avg_overall_trust": None,
            },
            "status": "NO_FEEDBACK_COLLECTED",
        }

    avg_usefulness = sum(r.report_usefulness for r in records) / total
    classification_acc_pct = (sum(1 for r in records if r.classification_accurate) / total) * 100.0
    avg_financial_clarity = sum(r.financial_clarity for r in records) / total
    avg_market_research = sum(r.market_research_usefulness for r in records) / total
    avg_relevance = sum(r.recommendation_relevance for r in records) / total
    avg_trust = sum(r.overall_trust_score for r in records) / total

    # Collect qualitative suggestions anonymized
    missing_info_samples = [r.missing_information for r in records if r.missing_information]
    confusing_output_samples = [r.confusing_outputs for r in records if r.confusing_outputs]

    return {
        "total_submissions": total,
        "metrics": {
            "avg_report_usefulness": round(avg_usefulness, 2),
            "classification_accuracy_pct": round(classification_acc_pct, 1),
            "avg_financial_clarity": round(avg_financial_clarity, 2),
            "avg_market_research_usefulness": round(avg_market_research, 2),
            "avg_recommendation_relevance": round(avg_relevance, 2),
            "avg_overall_trust": round(avg_trust, 2),
        },
        "qualitative_observations": {
            "missing_information_count": len(missing_info_samples),
            "confusing_outputs_count": len(confusing_output_samples),
        },
        "status": "ACTIVE_PILOT_DATA",
    }
