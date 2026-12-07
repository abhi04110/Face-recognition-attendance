from datetime import datetime
from typing import Optional

from langchain.tools import tool

from app.database.database import SessionLocal
from app.database.models import Attendance, Person
from app.routers.attendance_router import get_today_range


@tool
def get_today_attendance() -> dict:
    """
    Get today's attendance list from the database.

    Use this tool when the user asks:
    - today's attendance
    - who is present today
    - today's present students
    - today's attendance list
    """

    db = SessionLocal()

    try:
        start_of_day, start_of_tomorrow = get_today_range()

        records = (
            db.query(Attendance)
            .filter(
                Attendance.entry_time >= start_of_day,
                Attendance.entry_time < start_of_tomorrow
            )
            .order_by(
                Attendance.entry_time.asc()
            )
            .all()
        )

        attendance = []

        for record in records:
            attendance.append({
                "person_id": record.person.person_id,
                "name": record.person.name,
                "entry_time": (
                    record.entry_time.isoformat()
                    if record.entry_time
                    else None
                ),
                "confidence": record.confidence
            })

        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "total_present": len(attendance),
            "attendance": attendance
        }

    finally:
        db.close()


@tool
def get_student_attendance(person_id: str) -> dict:
    """
    Get attendance history of one student.

    Use this when the user asks about a specific student's
    attendance history.
    """

    db = SessionLocal()

    try:
        person = (
            db.query(Person)
            .filter(
                Person.person_id == person_id
            )
            .first()
        )

        if not person:
            return {
                "found": False,
                "message": f"No student found with ID {person_id}"
            }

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
            "found": True,
            "person_id": person.person_id,
            "name": person.name,
            "total_present_days": len(records),
            "attendance": [
                {
                    "date": record.entry_time.strftime("%Y-%m-%d"),
                    "entry_time": record.entry_time.isoformat(),
                    "confidence": record.confidence
                }
                for record in records
            ]
        }

    finally:
        db.close()


@tool
def get_registered_students() -> dict:
    """
    Get all students registered in the face recognition system.

    Use this when the user asks about registered students,
    total students, or when comparing present students
    with the complete student list.
    """

    db = SessionLocal()

    try:
        persons = (
            db.query(Person)
            .order_by(Person.id.asc())
            .all()
        )

        return {
            "total_students": len(persons),
            "students": [
                {
                    "person_id": person.person_id,
                    "name": person.name
                }
                for person in persons
            ]
        }

    finally:
        db.close()


@tool
def get_attendance_summary() -> dict:
    """
    Get today's attendance summary.

    Returns total registered students, total present students,
    and total absent students.
    """

    db = SessionLocal()

    try:
        start_of_day, start_of_tomorrow = get_today_range()

        total_students = (
            db.query(Person)
            .count()
        )

        present_records = (
            db.query(Attendance)
            .filter(
                Attendance.entry_time >= start_of_day,
                Attendance.entry_time < start_of_tomorrow
            )
            .all()
        )

        present_person_ids = {
            record.person_id
            for record in present_records
        }

        total_present = len(
            present_person_ids
        )

        total_absent = max(
            total_students - total_present,
            0
        )

        return {
            "total_students": total_students,
            "total_present": total_present,
            "total_absent": total_absent
        }

    finally:
        db.close()
