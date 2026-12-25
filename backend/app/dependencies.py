from dataclasses import dataclass
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.utils.jwt_handler import decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int | None
    role: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> AuthenticatedUser:
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    role = payload.get("role")
    user_id = payload.get("id")

    if role == "admin":
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid admin access token")
        return AuthenticatedUser(id=int(user_id), role="admin")

    if role != "user" or user_id is None:
        raise HTTPException(status_code=401, detail="Invalid access token")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")

    return AuthenticatedUser(id=user.id, role=user.role or "user")


def require_user_id(path_user_id: int, current_user: AuthenticatedUser) -> int:
    if current_user.role == "admin":
        return path_user_id
    if current_user.id != path_user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return path_user_id


def require_admin(current_user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def authenticate_websocket(token: str, db: Session) -> AuthenticatedUser:
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired access token")

    role = payload.get("role")
    user_id = payload.get("id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid access token")

    if role == "admin":
        return AuthenticatedUser(id=int(user_id), role="admin")

    if role != "user":
        raise HTTPException(status_code=401, detail="Invalid access token")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return AuthenticatedUser(id=user.id, role=user.role or "user")
