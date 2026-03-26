from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, UserResponse
from app.utils.security import hash_password, verify_password, create_access_token
from app.dependencies.auth import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=409, detail="Username already taken")

    user = User(
        username=body.username,
        email=body.email,
        password_hash=hash_password(body.password),
        role=body.role or "user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"id": str(user.id), "email": user.email, "role": user.role})
    logger.info(f"User registered: {user.email}")
    return {"success": True, "message": "User registered successfully", "data": {"user": UserResponse.model_validate(user), "token": token}}


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"id": str(user.id), "email": user.email, "role": user.role})
    logger.info(f"User logged in: {user.email}")
    return {"success": True, "message": "Login successful", "data": {"user": UserResponse.model_validate(user), "token": token}}


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {"success": True, "data": {"user": UserResponse.model_validate(current_user)}}
