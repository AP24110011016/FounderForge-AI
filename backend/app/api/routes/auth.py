from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.rate_limit import rate_limit_login, rate_limit_register
from app.core.security import (
    create_token,
    dummy_verify_password,
    revoke_token,
    validate_password_strength,
    verify_password,
)
from app.database import repositories as repo
from app.database.connection import get_db
from app.models.entities import User
from app.schemas.schemas import LoginIn, MessageResponse, RegisterIn, TokenOut, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=TokenOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_register)],
)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    """Registers a new founder user account with strict password validation."""
    # 1. Enforce password complexity and length guardrails
    is_valid, msg = validate_password_strength(body.password)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)

    # 2. Check for duplicate account registration
    if repo.get_user_by_email(db, body.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    # 3. Create user with salted PBKDF2 hash
    user = repo.create_user(db, body.email, body.password)
    access_token = create_token(
        user.id,
        email=user.email,
        is_admin=getattr(user, "is_admin", False),
    )
    return TokenOut(access_token=access_token, token_type="bearer")


@router.post(
    "/login",
    response_model=TokenOut,
    dependencies=[Depends(rate_limit_login)],
)
def login(body: LoginIn, db: Session = Depends(get_db)):
    """Authenticates user credentials, preventing user enumeration and brute-force attacks."""
    user = repo.get_user_by_email(db, body.email)

    if not user:
        # Perform constant-time dummy hashing to eliminate timing enumeration
        dummy_verify_password(body.password)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not getattr(user, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact support.",
        )

    access_token = create_token(
        user.id,
        email=user.email,
        is_admin=getattr(user, "is_admin", False),
    )
    return TokenOut(access_token=access_token, token_type="bearer")


@router.post("/logout", response_model=MessageResponse)
def logout(authorization: Optional[str] = Header(default=None)):
    """Revokes the current access token, immediately terminating the session."""
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
        revoke_token(token)
    return MessageResponse(status="ok", message="Successfully logged out.")


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(get_current_user)):
    """Returns details for the currently authenticated user."""
    return UserOut(
        id=user.id,
        email=user.email,
        is_active=getattr(user, "is_active", True),
        is_admin=getattr(user, "is_admin", False),
        created_at=user.created_at,
    )
