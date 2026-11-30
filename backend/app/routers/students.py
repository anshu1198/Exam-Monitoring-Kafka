from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import Student, User
from app.schemas.schemas import StudentCreate, StudentUpdate, StudentResponse
from app.services.auth_service import get_current_user
from app.services.student_service import (
    create_student, enrol_student_face, delete_biometric_data, delete_student
)

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("/", response_model=List[StudentResponse])
def list_students(
    search: Optional[str] = None,
    class_name: Optional[str] = None,
    section: Optional[str] = None,
    face_enrolled: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Student)
    if search:
        query = query.filter(
            (Student.name.ilike(f"%{search}%")) | (Student.roll_number.ilike(f"%{search}%"))
        )
    if class_name:
        query = query.filter(Student.class_name == class_name)
    if section:
        query = query.filter(Student.section == section)
    if face_enrolled is not None:
        query = query.filter(Student.face_enrolled == face_enrolled)
        
    return query.order_by(Student.name).all()

@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def add_student(
    student_in: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_student(db, student_in)

@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_in: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    update_data = student_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student

@router.delete("/{student_id}")
def remove_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_student(db, student_id)

@router.post("/{student_id}/enrol-face")
def enrol_face(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return enrol_student_face(db, student_id, file)

@router.delete("/{student_id}/biometrics")
def remove_biometric_data(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_biometric_data(db, student_id)

