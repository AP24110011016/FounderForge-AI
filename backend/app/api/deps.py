from typing import Optional

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_token
from app.database import repositories as repo
from app.database.connection import get_db
from app.models.entities import User


def get_current_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Authenticates the incoming request using a Bearer token or demo-mode fallback.

    Enforces token expiration, signature verification, token revocation check,
    and user active status.
    """
    if authorization:
        if not authorization.lower().startswith("bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization scheme. Use 'Bearer <token>'.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        raw_token = authorization[7:].strip()
        user_id = decode_token(raw_token)
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Your session has expired. Sign in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = db.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account no longer exists. Sign in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not getattr(user, "is_active", True):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account is inactive. Please contact support.",
            )

        return user

    # No authorization header provided
    if settings.DEMO_MODE:
        return repo.get_demo_user(db)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sign in to continue.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    """Ensures the authenticated user account is marked active."""
    if not getattr(user, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive. Please contact support.",
        )
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Ensures the authenticated user has administrative privileges."""
    if not getattr(user, "is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrative privileges required.",
        )
    return user
