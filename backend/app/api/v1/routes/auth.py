
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.workspace import CurrentUserResponse
from app.services.workspace import get_current_user_workspaces
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    LogoutRequest,
    TokenResponse,
)
from app.services.auth import (
    authenticate_user,
    create_login_session,
    rotate_refresh_token,
    logout_session,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db,
        credentials.email,
        credentials.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token, refresh_token = create_login_session(db, user)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    credentials: RefreshRequest,
    db: Session = Depends(get_db),
):
    result = rotate_refresh_token(
        db,
        credentials.refresh_token,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    access_token, refresh_token = result

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/logout")
def logout(
    credentials: LogoutRequest,
    db: Session = Depends(get_db),
):
    logout_session(db, credentials.refresh_token)

    return {"detail": "Logged out successfully"}


@router.get("/me", response_model=CurrentUserResponse)
def current_user_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_current_user_workspaces(db, current_user)
