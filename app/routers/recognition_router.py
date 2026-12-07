from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.database.models import User

from app.services.face_service import (
    get_embedding
)

from app.services.recognition_service import (
    find_matching_person
)

from app.utils.auth import (
    require_admin
)


router = APIRouter(

    prefix="/recognition",

    tags=["Recognition"]

)


@router.post("/recognize")
async def recognize_face(

    image: UploadFile = File(...),

    db: Session = Depends(
        get_db
    ),

    current_user: User = Depends(
        require_admin
    )
):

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

            "message": "Unknown person",

            "similarity": (

                round(similarity, 4)

                if similarity is not None

                else None

            )

        }


    return {

        "recognized": True,

        "person_id": person.person_id,

        "name": person.name,

        "similarity": round(
            similarity,
            4
        )

    }