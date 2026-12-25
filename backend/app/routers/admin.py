from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
from app.models.message import Message
from app.models.group import Group
from app.schemas.broadcast_schema import BroadcastMessageRequest
from app.dependencies import require_admin, AuthenticatedUser

router = APIRouter(prefix="/admin", tags=["Admin"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/broadcast")
def broadcast_message(
    request: BroadcastMessageRequest,
    db: Session = Depends(get_db),
    current_admin: AuthenticatedUser = Depends(require_admin),
):
    if current_admin.id is None:
        raise HTTPException(status_code=401, detail="Admin authentication required")
    admin_id = current_admin.id

    # fetch all users except admin
    users = db.query(User).filter(User.id != admin_id).all()

    if not users:
        raise HTTPException(status_code=404, detail="No users found to broadcast")

    # create message for each user
    for u in users:
        msg = Message(
            sender_id=admin_id,
            receiver_id=u.id,
            content=request.content,
            timestamp=datetime.utcnow()
        )
        db.add(msg)

    db.commit()

    return {
        "status": "success",
        "sent_to": len(users),
        "content": request.content,
        "sender_id": admin_id
    }


# 🔹 Notify single user
@router.post("/notify/{user_id}")
def notify_user(
    user_id: int,
    request: BroadcastMessageRequest,
    db: Session = Depends(get_db),
    current_admin: AuthenticatedUser = Depends(require_admin),
):
    if current_admin.id is None:
        raise HTTPException(status_code=401, detail="Admin authentication required")
    admin_id = current_admin.id

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    msg = Message(
        sender_id=admin_id,
        receiver_id=user.id,
        content=request.content,
        timestamp=datetime.utcnow()
    )
    db.add(msg)
    db.commit()

    return {
        "status": "success",
        "message": f"Notification sent to {user.username}",
        "content": request.content
    }

# 🔹 Get all users (names + IDs)
@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    current_admin: AuthenticatedUser = Depends(require_admin),
):
    users = db.query(User).all()
    return [{"id": u.id, "username": u.username} for u in users]

# 🔹 Get all groups (names + IDs)
@router.get("/groups")
def list_groups(
    db: Session = Depends(get_db),
    current_admin: AuthenticatedUser = Depends(require_admin),
):
    groups = db.query(Group).all()
    return [{"id": g.id, "name": g.name} for g in groups]

