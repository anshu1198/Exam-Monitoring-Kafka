import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.database.session import engine, Base, SessionLocal
from app.models.entities import User, Teacher, Classroom, UserRole
from app.core.security import get_password_hash
from app.routers import (
    auth, students, classrooms, sessions, monitoring, dashboard, reports, websocket,
    events, users, settings as settings_router,
    kafka_router, benchmark_router, fairness_router, dataset_router
)
from app.kafka.manager import kafka_manager

from sqlalchemy import text
# Initialize database tables
Base.metadata.create_all(bind=engine)

def seed_default_data():
    try:
        with engine.connect() as conn:
            conn.execute(text("ALTER TABLE students ADD COLUMN user_id INTEGER REFERENCES users(id);"))
            conn.commit()
    except Exception:
        pass

    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.email == "teacher@school.edu").first()
        if not admin_user:
            admin_user = User(
                email="teacher@school.edu",
                hashed_password=get_password_hash("Teacher@123"),
                full_name="Prof. Sarah Jenkins",
                role=UserRole.TEACHER.value,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)

            teacher_profile = Teacher(
                user_id=admin_user.id,
                department="Computer Science & Engineering",
                employee_id="TCH-2026-001",
                phone="+1-555-0199"
            )
            db.add(teacher_profile)

            # Sample Classroom
            sample_class = Classroom(
                name="B.Tech Computer Science - Room 402",
                code="CS-402",
                section="A",
                room_number="402",
                description="Advanced Artificial Intelligence & Computer Vision Lecture Hall",
                teacher_id=teacher_profile.id
            )
            db.add(sample_class)
            db.commit()
            print("Default teacher profile and classroom seeded successfully.")

        # Also ensure admin@classroom.ai exists
        alt_admin = db.query(User).filter(User.email == "admin@classroom.ai").first()
        if not alt_admin:
            alt_admin = User(
                email="admin@classroom.ai",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                role=UserRole.TEACHER.value,
                is_active=True
            )
            db.add(alt_admin)
            db.commit()

        # Also ensure student@school.edu exists
        def_student = db.query(User).filter(User.email == "student@school.edu").first()
        if not def_student:
            def_student = User(
                email="student@school.edu",
                hashed_password=get_password_hash("student123"),
                full_name="Rahul Sharma",
                role=UserRole.STUDENT.value,
                is_active=True
            )
            db.add(def_student)
            db.commit()
            db.refresh(def_student)
            stu = Student(
                user_id=def_student.id,
                name="Rahul Sharma",
                email="student@school.edu",
                roll_number="STU-2026-001",
                class_name="B.Tech CSE - Room 402",
                section="A",
                consent_given=True
            )
            db.add(stu)
            db.commit()
    except Exception as e:
        print(f"Startup seeding error: {e}")
    finally:
        db.close()

# Run seed immediately
seed_default_data()

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_default_data()
    try:
        kafka_manager.start_services()
    except Exception as e:
        print(f"Kafka background startup notice: {e}")
    yield
    try:
        kafka_manager.stop_services()
    except Exception:
        pass

app = FastAPI(
    title="Real-Time Exam Monitoring Using Apache Kafka with On-Device Computer Vision and Bias Auditing",
    version=settings.VERSION,
    description="Research-Oriented Real-Time Exam Monitoring, Apache Kafka Event Streaming, On-Device CV, and Reproducible Benchmarking Engine",
    lifespan=lifespan
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health Check Route
@app.get("/api/health")
def health_check():
    k_status = kafka_manager.get_cluster_status()
    return {
        "status": "healthy",
        "service": "Real-Time Exam Monitoring Using Apache Kafka",
        "version": settings.VERSION,
        "kafka_status": k_status.get("broker_status"),
        "kafka_connected": k_status.get("is_connected"),
        "models_loaded": {
            "face_detection": os.path.exists(settings.MODELS_DIR / "face_detection_yunet_2023mar.onnx"),
            "face_recognition": os.path.exists(settings.MODELS_DIR / "face_recognition_sface_2021dec.onnx"),
            "facial_expression": os.path.exists(settings.MODELS_DIR / "facial_expression_fer.onnx"),
            "yolo_detector": os.path.exists(settings.MODELS_DIR / "yolov8n.pt")
        }
    }

# Mount uploads and reports directories
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOADS_DIR)), name="uploads")
app.mount("/reports", StaticFiles(directory=str(settings.REPORTS_DIR)), name="reports")

# Include Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(students.router, prefix=settings.API_V1_STR)
app.include_router(classrooms.router, prefix=settings.API_V1_STR)
app.include_router(sessions.router, prefix=settings.API_V1_STR)
app.include_router(monitoring.router, prefix=settings.API_V1_STR)
app.include_router(dashboard.router, prefix=settings.API_V1_STR)
app.include_router(reports.router, prefix=settings.API_V1_STR)
app.include_router(websocket.router, prefix=settings.API_V1_STR)
app.include_router(events.router, prefix=settings.API_V1_STR)
app.include_router(users.router, prefix=settings.API_V1_STR)
app.include_router(settings_router.router, prefix=settings.API_V1_STR)
# Kafka & Research Benchmarking Routers
app.include_router(kafka_router.router, prefix=settings.API_V1_STR)
app.include_router(benchmark_router.router, prefix=settings.API_V1_STR)
app.include_router(fairness_router.router, prefix=settings.API_V1_STR)
app.include_router(dataset_router.router, prefix=settings.API_V1_STR)

from fastapi.responses import FileResponse

# Serve frontend static assets and SPA fallback
frontend_dist = settings.BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa_app(full_path: str):
        # Check if requested file exists directly in frontend_dist
        target = frontend_dist / full_path
        if target.is_file():
            return FileResponse(str(target))
        # Otherwise fallback to index.html for client-side React routing
        return FileResponse(str(frontend_dist / "index.html"))
