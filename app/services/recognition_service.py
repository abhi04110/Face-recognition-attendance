from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Person
from app.utils.config import SIMILARITY_THRESHOLD


def find_matching_person(
    db: Session,
    embedding: list[float]
):
    """
    Find the closest registered person
    using cosine similarity.
    """

    distance = (
        Person.embedding
        .cosine_distance(embedding)
        .label("distance")
    )

    result = (
        db.execute(
            select(Person, distance)
            .order_by(distance)
            .limit(1)
        )
        .first()
    )

    if result is None:
        return None, None

    person, cosine_distance = result

    similarity = (1 - float(cosine_distance))

    # Face is not similar enough
    if similarity < SIMILARITY_THRESHOLD:
        return None, similarity

    return person, similarity