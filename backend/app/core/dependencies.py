
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database.dependencies import get_db
from app.models.user import User
from app.services.auth import is_session_active

BearerScheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(BearerScheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)

        user_id = UUID(payload.get("sub"))
        session_id = UUID(payload.get("sid"))

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    if not is_session_active(db, session_id):
        raise credentials_exception

    user = db.get(User, user_id)

    if user is None:
        raise credentials_exception

    return user
