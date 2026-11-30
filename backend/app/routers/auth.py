from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.schemas import Token, UserCreate, UserResponse, UserLogin
from app.models.entities import User
from app.core.security import create_access_token
from app.services.auth_service import register_user, authenticate_user, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    user = register_user(db, user_in)
    student_id = user.student.id if user.student else None
    roll_number = user.student.roll_number if user.student else None
    class_name = user.student.class_name if user.student else None
    section = user.student.section if user.student else None
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        student_id=student_id,
        roll_number=roll_number,
        class_name=class_name,
        section=section,
        created_at=user.created_at
    )

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=user.id, role=user.role)
    student_id = user.student.id if user.student else None
    roll_number = user.student.roll_number if user.student else None
    class_name = user.student.class_name if user.student else None
    section = user.student.section if user.student else None
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "student_id": student_id,
        "roll_number": roll_number,
        "class_name": class_name,
        "section": section
    }

@router.post("/login-json", response_model=Token)
def login_json(credentials: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, credentials.email, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    access_token = create_access_token(subject=user.id, role=user.role)
    student_id = user.student.id if user.student else None
    roll_number = user.student.roll_number if user.student else None
    class_name = user.student.class_name if user.student else None
    section = user.student.section if user.student else None
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "student_id": student_id,
        "roll_number": roll_number,
        "class_name": class_name,
        "section": section
    }

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    student_id = current_user.student.id if current_user.student else None
    roll_number = current_user.student.roll_number if current_user.student else None
    class_name = current_user.student.class_name if current_user.student else None
    section = current_user.student.section if current_user.student else None
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        student_id=student_id,
        roll_number=roll_number,
        class_name=class_name,
        section=section,
        created_at=current_user.created_at
    )

