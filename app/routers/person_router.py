import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import Person, User
from app.services.face_service import get_embedding
from app.utils.auth import get_current_user, require_admin, hash_password


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "uploads" / "profile_images"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def get_file_extension(filename: str | None) -> str:
    """
    Get a safe image extension.
    """

    extension = Path(filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return ".jpg"

    return extension


def save_profile_image(
    person_id: str,
    image_bytes: bytes,
    original_filename: str | None
) -> str:
    """
    Save profile image and return its filesystem path.
    """

    extension = get_file_extension(
        original_filename
    )

    filename = (
        f"{person_id}_"
        f"{uuid.uuid4().hex}"
        f"{extension}"
    )

    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as file:
        file.write(image_bytes)

    return str(file_path)


def delete_profile_image(
    image_path: str | None
) -> None:
    """
    Delete profile image if it exists.
    """

    if not image_path:
        return

    try:
        path = Path(image_path)

        if path.exists() and path.is_file():
            path.unlink()

    except OSError:
        # File deletion failure should not crash
        # the whole API operation.
        pass


def image_url(image_path: str | None) -> str | None:
    """
    Convert filesystem path into browser URL.
    """

    if not image_path:
        return None

    filename = Path(image_path).name

    return (
        f"/uploads/profile_images/{filename}"
    )


router = APIRouter(
    prefix="/persons",
    tags=["Persons"]
)


@router.post("/register")
async def register_person(

    person_id: str = Form(...),

    name: str = Form(...),

    email: str = Form(...),

    password: str = Form(...),

    role: str = Form(...),

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_admin
    )
):

    person_id = person_id.strip()

    name = name.strip()

    email = email.strip().lower()

    role = role.strip().lower()


    if not person_id:

        raise HTTPException(
            status_code=400,
            detail="Person ID cannot be empty"
        )


    if not name:

        raise HTTPException(
            status_code=400,
            detail="Name cannot be empty"
        )


    if not email:

        raise HTTPException(
            status_code=400,
            detail="Email cannot be empty"
        )


    if "@" not in email:

        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )


    if role not in {

        "student",

        "employee"

    }:

        raise HTTPException(
            status_code=400,
            detail=(
                "Role must be student "
                "or employee"
            )
        )


    if len(password) < 6:

        raise HTTPException(
            status_code=400,
            detail=(
                "Password must be at least "
                "6 characters long"
            )
        )


    if len(password) > 72:

        raise HTTPException(
            status_code=400,
            detail=(
                "Password must not exceed "
                "72 characters"
            )
        )


    existing_person = (

        db.query(Person)

        .filter(
            Person.person_id == person_id
        )

        .first()

    )


    if existing_person:

        raise HTTPException(
            status_code=409,
            detail="Person ID already registered"
        )


    existing_user = (

        db.query(User)

        .filter(
            User.email == email
        )

        .first()

    )


    if existing_user:

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )


    image_bytes = await image.read()


    if not image_bytes:

        raise HTTPException(
            status_code=400,
            detail="Image file is empty"
        )


    try:

        embedding = get_embedding(

            image_bytes,

            strict=True

        )

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )


    saved_image_path = save_profile_image(

        person_id=person_id,

        image_bytes=image_bytes,

        original_filename=image.filename

    )


    try:

        person = Person(

            person_id=person_id,

            name=name,

            profile_image=saved_image_path,

            embedding=embedding.tolist()

        )


        db.add(person)

        db.flush()


        user = User(

            email=email,

            hashed_password=hash_password(
                password
            ),

            role=role,

            person_id=person.id

        )


        db.add(user)

        db.commit()

        db.refresh(person)

        db.refresh(user)


    except SQLAlchemyError:

        db.rollback()

        delete_profile_image(
            saved_image_path
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "Failed to register "
                "person and user account"
            )

        )


    return {

        "message": (
            "Person and user account "
            "registered successfully"
        ),

        "person": {

            "person_id": (
                person.person_id
            ),

            "name": person.name,

            "profile_image": image_url(
                person.profile_image
            )

        },

        "account": {

            "email": user.email,

            "role": user.role

        }

    }


@router.get("/")
def get_persons(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    persons = (
        db.query(Person)
        .order_by(Person.id.asc())
        .all()
    )

    if not persons:
        return {
            "message": "No persons registered yet",
            "total": 0,
            "persons": []
        }

    return {
        "message": "Persons fetched successfully",
        "total": len(persons),
        "persons": [
            {
                "id": person.id,
                "person_id": person.person_id,
                "name": person.name,
                "created_at": person.created_at,
                "profile_image": (
                    f"/uploads/{person.profile_image}"
                    if person.profile_image
                    else None
                )
            }
            for person in persons
        ]
    }


@router.get("/{person_id}")
def get_person(

    person_id: str,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        get_current_user
    )
):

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
                    "your own profile."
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


    return {

        "id": person.id,

        "person_id": person.person_id,

        "name": person.name,

        "profile_image": image_url(
            person.profile_image
        ),

        "created_at": person.created_at

    }

@router.put("/{person_id}")
async def update_person(
    person_id: str,
    name: str | None = Form(None),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    # Find person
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

    # UPDATE NAME

    if name is not None:

        name = name.strip()

        if not name:
            raise HTTPException(
                status_code=400,
                detail="Name cannot be empty"
            )

        person.name = name

    # UPDATE IMAGE

    old_image_path = person.profile_image
    new_image_path = None

    if image is not None:

        image_bytes = await image.read()

        if not image_bytes:
            raise HTTPException(
                status_code=400,
                detail="Image file is empty"
            )

        # Generate new embedding first
        try:
            embedding = get_embedding(
                image_bytes,
                strict=True
            )

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        # Save new image
        new_image_path = save_profile_image(
            person_id=person.person_id,
            image_bytes=image_bytes,
            original_filename=image.filename
        )

        # Update database values
        person.embedding = embedding.tolist()

        person.profile_image = new_image_path

    # SAVE DATABASE CHANGES

    try:
        db.commit()
        db.refresh(person)

    except SQLAlchemyError:
        db.rollback()

        # DB update failed.
        # Delete newly created image.
        if new_image_path:
            delete_profile_image(
                new_image_path
            )

        raise HTTPException(
            status_code=500,
            detail="Failed to update person"
        )

    # DELETE OLD IMAGE

    if (
        new_image_path
        and old_image_path
        and old_image_path != new_image_path
    ):
        delete_profile_image(
            old_image_path
        )

    return {
        "message": "Person updated successfully",
        "person_id": person.person_id,
        "name": person.name,
        "profile_image": image_url(
            person.profile_image
        )
    }


@router.delete("/{person_id}")
def delete_person(
    person_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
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

    # Save image path before deleting DB record
    old_image_path = person.profile_image

    try:
        # Because of cascade="all, delete-orphan",
        # attendance records of this person will also
        # be deleted.
        db.delete(person)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to delete person"
        )

    # Delete physical profile image
    delete_profile_image(
        old_image_path
    )

    return {
        "message": "Person and profile image deleted successfully",
        "person_id": person_id
    }