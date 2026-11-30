from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.entities import Classroom, ClassroomStudentAssignment, Student, User
from app.schemas.schemas import ClassroomCreate, ClassroomUpdate, ClassroomResponse, AssignStudentsRequest, StudentResponse
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/classrooms", tags=["Classrooms"])

@router.get("/", response_model=List[ClassroomResponse])
def list_classrooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    classrooms = db.query(Classroom).all()
    results = []
    for c in classrooms:
        st_count = db.query(ClassroomStudentAssignment).filter(
            ClassroomStudentAssignment.classroom_id == c.id
        ).count()
        results.append(ClassroomResponse(
            id=c.id,
            name=c.name,
            code=c.code,
            section=c.section,
            room_number=c.room_number,
            description=c.description,
            teacher_id=c.teacher_id,
            student_count=st_count,
            created_at=c.created_at
        ))
    return results

@router.post("/", response_model=ClassroomResponse, status_code=status.HTTP_201_CREATED)
def create_classroom(
    class_in: ClassroomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(Classroom).filter(Classroom.code == class_in.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Classroom code already exists.")

    teacher_id = current_user.teacher.id if current_user.teacher else None
    new_class = Classroom(
        name=class_in.name,
        code=class_in.code,
        section=class_in.section,
        room_number=class_in.room_number,
        description=class_in.description,
        teacher_id=teacher_id
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    return ClassroomResponse(
        id=new_class.id,
        name=new_class.name,
        code=new_class.code,
        section=new_class.section,
        room_number=new_class.room_number,
        description=new_class.description,
        teacher_id=new_class.teacher_id,
        student_count=0,
        created_at=new_class.created_at
    )

@router.get("/{classroom_id}/students", response_model=List[StudentResponse])
def get_classroom_students(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    assignments = db.query(ClassroomStudentAssignment).filter(
        ClassroomStudentAssignment.classroom_id == classroom_id
    ).all()
    student_ids = [a.student_id for a in assignments]
    return db.query(Student).filter(Student.id.in_(student_ids)).all()

@router.post("/{classroom_id}/students")
def assign_students(
    classroom_id: int,
    request: AssignStudentsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    for s_id in request.student_ids:
        exists = db.query(ClassroomStudentAssignment).filter(
            ClassroomStudentAssignment.classroom_id == classroom_id,
            ClassroomStudentAssignment.student_id == s_id
        ).first()
        if not exists:
            assignment = ClassroomStudentAssignment(classroom_id=classroom_id, student_id=s_id)
            db.add(assignment)

    db.commit()
    return {"message": f"Successfully assigned {len(request.student_ids)} students to classroom."}

@router.put("/{classroom_id}", response_model=ClassroomResponse)
def update_classroom(
    classroom_id: int,
    class_in: ClassroomUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    if class_in.name is not None:
        classroom.name = class_in.name
    if class_in.code is not None:
        # Check uniqueness if changed
        if class_in.code != classroom.code:
            existing = db.query(Classroom).filter(Classroom.code == class_in.code).first()
            if existing:
                raise HTTPException(status_code=400, detail="Classroom code already in use")
        classroom.code = class_in.code
    if class_in.section is not None:
        classroom.section = class_in.section
    if class_in.room_number is not None:
        classroom.room_number = class_in.room_number
    if class_in.description is not None:
        classroom.description = class_in.description

    db.commit()
    db.refresh(classroom)

    st_count = db.query(ClassroomStudentAssignment).filter(
        ClassroomStudentAssignment.classroom_id == classroom.id
    ).count()

    return ClassroomResponse(
        id=classroom.id,
        name=classroom.name,
        code=classroom.code,
        section=classroom.section,
        room_number=classroom.room_number,
        description=classroom.description,
        teacher_id=classroom.teacher_id,
        student_count=st_count,
        created_at=classroom.created_at
    )

@router.delete("/{classroom_id}")
def delete_classroom(
    classroom_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    classroom = db.query(Classroom).filter(Classroom.id == classroom_id).first()
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    # Delete assignments and cascade
    db.query(ClassroomStudentAssignment).filter(ClassroomStudentAssignment.classroom_id == classroom_id).delete()
    db.delete(classroom)
    db.commit()
    return {"message": "Classroom deleted successfully"}


