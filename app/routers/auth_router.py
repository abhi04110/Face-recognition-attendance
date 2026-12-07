import re

from fastapi import (
    APIRouter,
    Depends,
    Form,
    HTTPException,
    status
)

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.database.models import (
    Person,
    User
)

from app.utils.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


def validate_email(
    email: str
) -> str:

    clean_email = email.strip().lower()

    pattern = (
        r"^[a-zA-Z0-9_.+-]+"
        r"@[a-zA-Z0-9-]+"
        r"\.[a-zA-Z0-9-.]+$"
    )

    if not clean_email:

        raise HTTPException(
            status_code=400,
            detail="Email cannot be empty"
        )

    if not re.match(
        pattern,
        clean_email
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid email format"
        )

    return clean_email


def validate_password(
    password: str
):

    if not password:

        raise HTTPException(
            status_code=400,
            detail="Password cannot be empty"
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


@router.post("/login")
def login(

    email: str = Form(...),

    password: str = Form(...),

    db: Session = Depends(get_db)
):

    clean_email = validate_email(
        email
    )

    user = (
        db.query(User)
        .filter(
            User.email == clean_email
        )
        .first()
    )

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    if not verify_password(
        password,
        user.hashed_password
    ):

        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(
        {
            "sub": user.email,
            "role": user.role,
            "user_id": user.id
        }
    )

    return {

        "message": "Login successful",

        "access_token": access_token,

        "token_type": "bearer",

        "email": user.email,

        "role": user.role,

        "person_id": (
            user.person.person_id
            if user.person
            else None
        )
    }


@router.post("/create-admin")
def create_admin(

    email: str = Form(...),

    password: str = Form(...),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_admin
    )
):

    clean_email = validate_email(
        email
    )

    validate_password(
        password
    )

    existing_user = (
        db.query(User)
        .filter(
            User.email == clean_email
        )
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_admin = User(

        email=clean_email,

        hashed_password=hash_password(
            password
        ),

        role="admin"
    )

    try:

        db.add(
            new_admin
        )

        db.commit()

        db.refresh(
            new_admin
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to create admin"
        )

    return {

        "message": (
            "New admin created successfully"
        ),

        "id": new_admin.id,

        "email": new_admin.email,

        "role": new_admin.role
    }


@router.get("/me")
def get_my_profile(

    current_user: User = Depends(
        get_current_user
    )
):

    person_data = None

    if current_user.person:

        person_data = {

            "person_id": (
                current_user.person.person_id
            ),

            "name": (
                current_user.person.name
            )
        }

    return {

        "id": current_user.id,

        "email": current_user.email,

        "role": current_user.role,

        "person": person_data,

        "created_at": (
            current_user.created_at
        )
    }