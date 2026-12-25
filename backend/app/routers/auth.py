import re

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import ADMIN_PASSWORD, ADMIN_USERNAME, ADMIN_ID
from app.database import SessionLocal
from app.models.user import User
from app.utils.file_upload import save_file
from app.utils.jwt_handler import create_token, decode_token
from app.utils.password_hash import verify_password
from app.utils.password_hash import hash_password

router = APIRouter(prefix="/auth", tags=["Auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

class LoginRequest(BaseModel):
    identifier: str
    password: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    identifier = credentials.identifier
    password = credentials.password

    # check admin login
    if identifier == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        if not ADMIN_ID:
            raise HTTPException(status_code=500, detail="Admin account is not configured")
        token = create_token({"id": ADMIN_ID, "role": "admin", "email": identifier})
        return {"success": True, "token": token, "role": "admin"}

    # try email
    user = db.query(User).filter(User.email == identifier).first()

    # fallback to username
    if not user:
        user = db.query(User).filter(User.username == identifier).first()

    if not user or not verify_password(password, user.password):
        return {"success": False, "message": "Invalid credentials"}

    token = create_token({"id": user.id, "email": user.email, "role": "user"})
    return {"success": True, "token": token, "role": "user"}


@router.post("/register")
async def register(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    phone: str = Form(None),
    avatar: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    username = username.strip()
    email = email.strip().lower()

    if not username or len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters")

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise HTTPException(status_code=400, detail="Invalid email format")

    existing_user = db.query(User).filter((User.email == email) | (User.username == username)).first()
    if existing_user:
        if existing_user.email == email:
            raise HTTPException(status_code=400, detail="Email already exists")
        raise HTTPException(status_code=400, detail="Username already exists")

    if phone:
        existing_user = db.query(User).filter(User.phone == phone).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Phone number already registered")

        pattern = r"^\+255\d{9}$"
        if not re.match(pattern, phone):
            raise HTTPException(status_code=400, detail="Phone must be in format +255XXXXXXXXX")

    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    try:
        hashed_password = hash_password(password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    avatar_url = None
    if avatar:
        try:
            avatar_url = save_file(avatar, f"uploads/avatars/{avatar.filename}")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    new_user = User(
        username=username,
        email=email,
        phone=phone,
        password=hashed_password,
        avatar=avatar_url
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "id": new_user.id,
        "avatar_url": avatar_url
    }
