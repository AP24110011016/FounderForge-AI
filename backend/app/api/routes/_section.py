from fastapi import HTTPException

from app.database import repositories as repo


def section(db, idea_id: int, user_id: int, key: str):
    report = repo.latest_report_for_idea(db, idea_id, user_id)
    if not report:
        raise HTTPException(404, "No report yet. Run validation for this idea first.")
    return report.data[key]
