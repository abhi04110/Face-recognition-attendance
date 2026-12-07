from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Attendance, Person, User

from app.services.face_service import get_embedding
from app.services.recognition_service import find_matching_person

from app.utils.auth import (
    get_current_user,
    require_admin
)


router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


INDIA_TZ = ZoneInfo("Asia/Kolkata")


def get_today_range():
    """
    Return today's start and tomorrow's start
    according to India time.
    """

    now = datetime.now(INDIA_TZ)

    today = now.date()

    start_of_day = datetime.combine(
        today,
        time.min
    )

    tomorrow = today + timedelta(days=1)

    start_of_tomorrow = datetime.combine(
        tomorrow,
        time.min
    )

    return (
        start_of_day,
        start_of_tomorrow
    )


@router.post("/entry")
async def mark_entry(

    image: UploadFile = File(...),

    db: Session = Depends(get_db)

):
    """
    Public attendance endpoint.

    No login required.

    Anyone can submit a face image
    to mark attendance.
    """

    image_bytes = await image.read()


    if not image_bytes:

        raise HTTPException(
            status_code=400,
            detail="Image file is empty"
        )


    try:

        embedding = get_embedding(

            image_bytes,

            strict=False

        )


    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )


    person, similarity = find_matching_person(

        db,

        embedding.tolist()

    )


    if person is None:

        return {

            "recognized": False,

            "attendance_marked": False,

            "message": "Unknown person",

            "similarity": (

                round(similarity, 4)

                if similarity is not None

                else None

            )

        }


    start_of_day, start_of_tomorrow = (
        get_today_range()
    )


    existing_today = (

        db.query(Attendance)

        .filter(

            Attendance.person_id == person.id,

            Attendance.entry_time >= start_of_day,

            Attendance.entry_time < start_of_tomorrow

        )

        .first()

    )


    if existing_today:

        return {

            "recognized": True,

            "attendance_marked": False,

            "message": (
                "Attendance already marked today"
            ),

            "person_id": person.person_id,

            "name": person.name,

            "similarity": round(
                similarity,
                4
            ),

            "entry_time": (
                existing_today.entry_time
            )

        }


    attendance = Attendance(

        person_id=person.id,

        confidence=similarity

    )


    db.add(
        attendance
    )


    try:

        db.commit()

        db.refresh(
            attendance
        )


    except Exception:

        db.rollback()

        raise HTTPException(

            status_code=500,

            detail=(
                "Failed to mark attendance"
            )

        )


    return {

        "recognized": True,

        "attendance_marked": True,

        "message": (
            "Attendance marked successfully"
        ),

        "person_id": person.person_id,

        "name": person.name,

        "similarity": round(
            similarity,
            4
        ),

        "entry_time": attendance.entry_time

    }


@router.get("/today")
def get_today_attendance(

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_admin
    )

):
    """
    Admin only.

    Get today's attendance.
    """

    start_of_day, start_of_tomorrow = (
        get_today_range()
    )


    records = (

        db.query(Attendance)

        .filter(

            Attendance.entry_time >= start_of_day,

            Attendance.entry_time < start_of_tomorrow

        )

        .order_by(

            Attendance.entry_time.desc()

        )

        .all()

    )


    if not records:

        return {

            "message": (
                "No attendance recorded today"
            ),

            "total": 0,

            "attendance": []

        }


    return {

        "message": (
            "Today's attendance fetched successfully"
        ),

        "total": len(records),

        "attendance": [

            {

                "id": record.id,

                "person_id": (
                    record.person.person_id
                ),

                "person_name": (
                    record.person.name
                ),

                "entry_time": (
                    record.entry_time
                ),

                "confidence": (
                    record.confidence
                )

            }

            for record in records

        ]

    }


@router.get("/")
def get_attendance(

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_admin
    )

):
    """
    Admin only.

    Get all attendance records.
    """

    records = (

        db.query(Attendance)

        .order_by(

            Attendance.entry_time.desc()

        )

        .all()

    )


    if not records:

        return {

            "message": (
                "No attendance records found"
            ),

            "total": 0,

            "attendance": []

        }


    return {

        "message": (
            "All attendance fetched successfully"
        ),

        "total": len(records),

        "attendance": [

            {

                "id": record.id,

                "person_id": (
                    record.person.person_id
                ),

                "person_name": (
                    record.person.name
                ),

                "entry_time": (
                    record.entry_time
                ),

                "confidence": (
                    record.confidence
                )

            }

            for record in records

        ]

    }


@router.get("/my-attendance")
def get_my_attendance(

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )

):
    """
    Student or employee can
    see their own attendance.
    """

    if current_user.role == "admin":

        raise HTTPException(

            status_code=403,

            detail=(
                "This endpoint is only for "
                "students and employees"
            )

        )


    if not current_user.person:

        raise HTTPException(

            status_code=404,

            detail=(
                "No person profile is "
                "linked to this account"
            )

        )


    person = current_user.person


    records = (

        db.query(Attendance)

        .filter(

            Attendance.person_id == person.id

        )

        .order_by(

            Attendance.entry_time.desc()

        )

        .all()

    )


    return {

        "person_id": (
            person.person_id
        ),

        "name": (
            person.name
        ),

        "total_entries": (
            len(records)
        ),

        "attendance": [

            {

                "attendance_id": (
                    record.id
                ),

                "entry_time": (
                    record.entry_time
                ),

                "confidence": (
                    record.confidence
                )

            }

            for record in records

        ]

    }


@router.get("/person/{person_id}")
def get_person_attendance(

    person_id: str,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )

):
    """
    Admin can view anyone's attendance.

    Student and employee can only
    view their own attendance.
    """

    if current_user.role in {

        "student",

        "employee"

    }:

        if not current_user.person:

            raise HTTPException(

                status_code=403,

                detail=(
                    "No person profile is "
                    "linked to this account"
                )

            )


        if (

            current_user.person.person_id
            != person_id

        ):

            raise HTTPException(

                status_code=403,

                detail=(
                    "Permission denied: "
                    "You can only view "
                    "your own attendance"
                )

            )


    person = (

        db.query(Person)

        .filter(

            Person.person_id == person_id

        )

        .first()

    )


    if not person:

        raise HTTPException(

            status_code=404,

            detail="Person not found"

        )


    records = (

        db.query(Attendance)

        .filter(

            Attendance.person_id == person.id

        )

        .order_by(

            Attendance.entry_time.desc()

        )

        .all()

    )


    return {

        "person_id": (
            person.person_id
        ),

        "name": (
            person.name
        ),

        "total_entries": (
            len(records)
        ),

        "attendance": [

            {

                "attendance_id": (
                    record.id
                ),

                "entry_time": (
                    record.entry_time
                ),

                "confidence": (
                    record.confidence
                )

            }

            for record in records

        ]

    }