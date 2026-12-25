from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.privacy import Privacy
from app.schemas.privacy_schema import PrivacyCreate, PrivacyResponse
from app.dependencies import get_current_user, AuthenticatedUser, require_user_id

router = APIRouter(prefix="/user/{user_id}/settings", tags=["Privacy"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=PrivacyResponse)
def set_privacy(
    privacy: PrivacyCreate,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    user_id = require_user_id(user_id, current_user)
    new_privacy = Privacy(
        user_id=user_id,
        setting=privacy.setting,
        value=privacy.value
    )
    db.add(new_privacy)
    db.commit()
    db.refresh(new_privacy)
    return new_privacy

