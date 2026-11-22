"""Data Access Repository Layer for FounderForge AI 2.0.

Provides encapsulated data access operations for Users, Ideas, and Reports
with transaction rollback guards and demo-mode fallbacks.
"""
from typing import Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.entities import Idea, Report, User

DEMO_EMAIL = "demo@founderforge.local"

# Phase 4.5 Performance Optimization: In-Memory Demo User ID Cache
_demo_user_id_cache: Optional[int] = None


def clear_demo_user_cache() -> None:
    """Clears the cached demo user ID."""
    global _demo_user_id_cache
    _demo_user_id_cache = None


def is_demo_user(db: Session, user_id: int) -> bool:
    """Checks if the given user_id corresponds to the shared demo user."""
    global _demo_user_id_cache
    if _demo_user_id_cache is not None:
        return _demo_user_id_cache == user_id
    demo = get_user_by_email(db, DEMO_EMAIL)
    if demo:
        _demo_user_id_cache = demo.id
        return demo.id == user_id
    return False


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Retrieves a user by lowercase email address."""
    return db.query(User).filter(User.email == email.lower().strip()).first()


def create_user(
    db: Session,
    email: str,
    password: str,
    is_active: bool = True,
    is_admin: bool = False,
) -> User:
    """Creates a new user account with hashed password and rollback protection."""
    try:
        user = User(
            email=email.lower().strip(),
            password_hash=hash_password(password),
            is_active=is_active,
            is_admin=is_admin,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        if user.email == DEMO_EMAIL:
            global _demo_user_id_cache
            _demo_user_id_cache = user.id
        return user
    except Exception:
        db.rollback()
        raise


def get_demo_user(db: Session) -> User:
    """Retrieves or creates the default shared demo user account."""
    global _demo_user_id_cache
    user = get_user_by_email(db, DEMO_EMAIL)
    if user:
        _demo_user_id_cache = user.id
        return user
    user = create_user(db, DEMO_EMAIL, "demo-not-a-real-login", is_active=True, is_admin=False)
    _demo_user_id_cache = user.id
    return user


def create_idea(db: Session, user_id: int, payload: dict) -> Idea:
    """Persists a new startup idea intake submission."""
    try:
        idea = Idea(user_id=user_id, title=payload["title"], payload=payload)
        db.add(idea)
        db.commit()
        db.refresh(idea)
        return idea
    except Exception:
        db.rollback()
        raise


def get_idea(db: Session, idea_id: int, user_id: int) -> Optional[Idea]:
    """Retrieves a specific idea with strict tenant ownership verification."""
    idea = db.query(Idea).filter(Idea.id == idea_id, Idea.user_id == user_id).first()
    if idea:
        return idea

    # Fall back to demo items ONLY if caller is the shared demo user and DEMO_MODE is enabled
    if settings.DEMO_MODE and is_demo_user(db, user_id):
        return db.query(Idea).filter(Idea.id == idea_id).first()

    return None


def count_ideas(db: Session, user_id: int) -> int:
    """Returns the total number of ideas accessible to this user."""
    if settings.DEMO_MODE and is_demo_user(db, user_id):
        cnt = db.query(Idea).filter(Idea.user_id == user_id).count()
        if cnt == 0:
            return db.query(Idea).count()
        return cnt
    return db.query(Idea).filter(Idea.user_id == user_id).count()


def list_ideas(
    db: Session,
    user_id: int,
    limit: Optional[int] = None,
    offset: int = 0,
) -> list[Idea]:
    """Lists ideas for the user with strict tenant isolation and optional pagination."""
    if settings.DEMO_MODE and is_demo_user(db, user_id):
        query = db.query(Idea).filter(Idea.user_id == user_id).order_by(Idea.id.desc())
        if query.first() is None:
            query = db.query(Idea).order_by(Idea.id.desc())
    else:
        query = db.query(Idea).filter(Idea.user_id == user_id).order_by(Idea.id.desc())

    if offset > 0:
        query = query.offset(offset)
    if limit is not None and limit > 0:
        query = query.limit(limit)

    return query.all()


def create_report(db: Session, idea: Idea, data: dict) -> Report:
    """Persists a generated startup validation report linked to its source idea."""
    try:
        report = Report(
            idea_id=idea.id,
            user_id=idea.user_id,
            overall_score=data["validation"]["overall_score"],
            data=data,
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        return report
    except Exception:
        db.rollback()
        raise


def get_report(db: Session, report_id: int, user_id: int) -> Optional[Report]:
    """Retrieves a generated report by ID with strict tenant ownership verification."""
    report = db.query(Report).filter(Report.id == report_id, Report.user_id == user_id).first()
    if report:
        return report

    if settings.DEMO_MODE and is_demo_user(db, user_id):
        return db.query(Report).filter(Report.id == report_id).first()

    return None


def count_reports(db: Session, user_id: int) -> int:
    """Returns the total number of reports accessible to this user."""
    if settings.DEMO_MODE and is_demo_user(db, user_id):
        cnt = db.query(Report).filter(Report.user_id == user_id).count()
        if cnt == 0:
            return db.query(Report).count()
        return cnt
    return db.query(Report).filter(Report.user_id == user_id).count()


def list_reports(
    db: Session,
    user_id: int,
    limit: Optional[int] = None,
    offset: int = 0,
) -> list[Report]:
    """Lists validation reports for the current user with strict tenant isolation and optional pagination."""
    if settings.DEMO_MODE and is_demo_user(db, user_id):
        query = db.query(Report).filter(Report.user_id == user_id).order_by(Report.id.desc())
        if query.first() is None:
            query = db.query(Report).order_by(Report.id.desc())
    else:
        query = db.query(Report).filter(Report.user_id == user_id).order_by(Report.id.desc())

    if offset > 0:
        query = query.offset(offset)
    if limit is not None and limit > 0:
        query = query.limit(limit)

    return query.all()


def latest_report_for_idea(db: Session, idea_id: int, user_id: int) -> Optional[Report]:
    """Retrieves the most recent validation report generated for a given idea."""
    report = (
        db.query(Report)
        .filter(Report.idea_id == idea_id, Report.user_id == user_id)
        .order_by(Report.id.desc())
        .first()
    )
    if report:
        return report

    if settings.DEMO_MODE and is_demo_user(db, user_id):
        return (
            db.query(Report)
            .filter(Report.idea_id == idea_id)
            .order_by(Report.id.desc())
            .first()
        )

    return None
