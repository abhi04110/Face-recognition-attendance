from datetime import datetime

from pgvector.sqlalchemy import VECTOR

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database.database import Base

from app.utils.config import (
    EMBEDDING_DIMENSION
)


class Person(Base):

    __tablename__ = "persons"


    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )


    person_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )


    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )


    profile_image: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )


    embedding: Mapped[list[float]] = mapped_column(
        VECTOR(EMBEDDING_DIMENSION),
        nullable=False
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


    attendance_records = relationship(
        "Attendance",
        back_populates="person",
        cascade="all, delete-orphan"
    )


    user = relationship(
        "User",
        back_populates="person",
        uselist=False,
        cascade="all, delete-orphan"
    )


class Attendance(Base):

    __tablename__ = "attendance"


    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )


    person_id: Mapped[int] = mapped_column(
        ForeignKey(
            "persons.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )


    entry_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        index=True
    )


    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )


    person = relationship(
        "Person",
        back_populates="attendance_records"
    )


class User(Base):

    __tablename__ = "users"


    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )


    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )


    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )


    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )


    person_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "persons.id",
            ondelete="CASCADE"
        ),
        unique=True,
        nullable=True
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


    person = relationship(
        "Person",
        back_populates="user"
    )