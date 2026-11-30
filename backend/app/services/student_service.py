import os
import shutil
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from app.config import settings
from app.models.entities import Student, StudentFaceEnrolment, ClassroomStudentAssignment
from app.schemas.schemas import StudentCreate, StudentUpdate
from app.computer_vision.face_detection import FaceDetector
from app.computer_vision.face_recognition import FaceRecognizer

face_detector = FaceDetector()
face_recognizer = FaceRecognizer()

def create_student(db: Session, student_in: StudentCreate) -> Student:
    existing = db.query(Student).filter(Student.roll_number == student_in.roll_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Student with roll number '{student_in.roll_number}' already exists."
        )
        
    student = Student(
        roll_number=student_in.roll_number,
        name=student_in.name,
        email=student_in.email,
        class_name=student_in.class_name,
        section=student_in.section,
        consent_given=student_in.consent_given,
        face_enrolled=False
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

def enrol_student_face(db: Session, student_id: int, file: UploadFile) -> Dict[str, Any]:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if not student.consent_given:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Student has not provided biometric consent for facial enrolment."
        )

    # Save uploaded file
    student_dir = settings.UPLOADS_DIR / "students"
    file_ext = Path(file.filename).suffix or ".jpg"
    filename = f"student_{student_id}_{int(os.times().elapsed)}{file_ext}"
    saved_path = student_dir / filename

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Read image with OpenCV
    img = cv2.imread(str(saved_path))
    if img is None:
        if saved_path.exists():
            saved_path.unlink()
        raise HTTPException(status_code=400, detail="Invalid image file uploaded.")

    # Detect face
    faces = face_detector.detect(img)
    if len(faces) == 0:
        if saved_path.exists():
            saved_path.unlink()
        raise HTTPException(status_code=400, detail="No clear face detected in the uploaded photograph.")

    # Select the largest face if multiple faces are present
    best_face = max(faces, key=lambda f: (f["bbox"][2] - f["bbox"][0]) * (f["bbox"][3] - f["bbox"][1]))
    bbox = best_face["bbox"]
    face_w = bbox[2] - bbox[0]
    face_h = bbox[3] - bbox[1]

    if face_w < 60 or face_h < 60:
        if saved_path.exists():
            saved_path.unlink()
        raise HTTPException(status_code=400, detail="Detected face is too small or distant for reliable biometric enrolment.")

    # Extract embedding
    embedding = face_recognizer.extract_embedding(img, best_face["raw_face"])
    if embedding is None:
        if saved_path.exists():
            saved_path.unlink()
        raise HTTPException(status_code=500, detail="Failed to extract facial embedding features.")

    # Delete old enrolment if exists
    existing_enrol = db.query(StudentFaceEnrolment).filter(StudentFaceEnrolment.student_id == student_id).first()
    if existing_enrol:
        if existing_enrol.image_path and os.path.exists(existing_enrol.image_path):
            try:
                os.remove(existing_enrol.image_path)
            except Exception:
                pass
        db.delete(existing_enrol)
        db.commit()

    # Save new enrolment
    new_enrol = StudentFaceEnrolment(
        student_id=student.id,
        embedding_data=embedding.tolist(),
        quality_score=round(best_face["confidence"], 3),
        image_path=str(saved_path)
    )
    db.add(new_enrol)

    student.photograph_path = str(saved_path)
    student.face_enrolled = True
    db.commit()
    db.refresh(student)

    return {
        "message": f"Face successfully enrolled for student {student.name}",
        "student_id": student.id,
        "quality_score": best_face["confidence"],
        "face_enrolled": True
    }

def delete_biometric_data(db: Session, student_id: int):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    enrolment = db.query(StudentFaceEnrolment).filter(StudentFaceEnrolment.student_id == student_id).first()
    if enrolment:
        if enrolment.image_path and os.path.exists(enrolment.image_path):
            try:
                os.remove(enrolment.image_path)
            except Exception:
                pass
        db.delete(enrolment)

    student.face_enrolled = False
    student.photograph_path = None
    db.commit()
    return {"message": "Biometric data securely deleted."}

def delete_student(db: Session, student_id: int):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
        
    delete_biometric_data(db, student_id)
    db.delete(student)
    db.commit()
    return {"message": "Student record deleted successfully."}

def get_enrolled_students_for_classroom(db: Session, classroom_id: int) -> List[Dict[str, Any]]:
    """
    Returns list of enrolled students in classroom with embeddings ready for pipeline matching.
    """
    assignments = db.query(ClassroomStudentAssignment).filter(
        ClassroomStudentAssignment.classroom_id == classroom_id
    ).all()
    
    student_ids = [a.student_id for a in assignments]
    if not student_ids:
        # Fall back to all enrolled students if none assigned yet
        students = db.query(Student).filter(Student.face_enrolled == True).all()
    else:
        students = db.query(Student).filter(Student.id.in_(student_ids), Student.face_enrolled == True).all()

    enrolled_data = []
    for s in students:
        if s.enrolment and s.enrolment.embedding_data:
            enrolled_data.append({
                "student_id": s.id,
                "name": s.name,
                "roll_number": s.roll_number,
                "embedding": np.array(s.enrolment.embedding_data, dtype=np.float32)
            })
    return enrolled_data

