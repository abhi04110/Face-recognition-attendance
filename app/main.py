from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database.database import Base, SessionLocal, engine
from app.database import models

from app.database.models import User
from app.utils.auth import hash_password

from app.utils.config import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD
from app.routers.auth_router import router as auth_router
from app.routers.person_router import router as person_router
from app.routers.recognition_router import router as recognition_router

from app.routers.attendance_router import router as attendance_router
from app.routers.agent_router import router as agent_router


BASE_DIR = Path( __file__ ).resolve().parents[1]

UPLOADS_DIR = (BASE_DIR / "uploads")

PROFILE_IMAGES_DIR = (UPLOADS_DIR / "profile_images")

PROFILE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

Base.metadata.create_all(bind=engine)
def init_default_admin():
    db = SessionLocal()

    try:
        admin = (

            db.query(User)

            .filter(User.role == "admin")

            .first()

        )


        if not admin:
            default_admin = User(

                email=(
                    DEFAULT_ADMIN_EMAIL
                    .strip()
                    .lower()
                ),

                hashed_password=hash_password(

                    DEFAULT_ADMIN_PASSWORD

                ),

                role="admin"

            )


            db.add(
                default_admin
            )

            db.commit()

            print("Default admin created")


    except Exception as error:
        db.rollback()

        print("Default admin error:", error)

    finally:
        db.close()


init_default_admin()

app = FastAPI(

    title=(
        "Face Recognition & "
        "Attendance System"
    ),

    description=(
        "Face Recognition and "
        "Attendance Management System "
        "with Authentication and "
        "Role Based Authorization"
    ),

    version="2.0.0"

)


@app.get("/")
def home():

    return {

        "message": (
            "Face Recognition API "
            "is running"
        )

    }


app.include_router(auth_router)
app.include_router(person_router)
app.include_router(recognition_router)
app.include_router(attendance_router)
app.include_router(agent_router)

app.mount(

    "/uploads",

    StaticFiles(
        directory=str(
            UPLOADS_DIR
        )
    ),

    name="uploads"

)