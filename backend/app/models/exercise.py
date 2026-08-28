import uuid
from typing import Any

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ExerciseDifficulty
from app.models.mixins import TimestampMixin


class Exercise(TimestampMixin, Base):
    __tablename__ = "exercises"
    __table_args__ = (UniqueConstraint("lecture_id", "position", name="uq_exercises_lecture_position"), CheckConstraint("position >= 0", name="ck_exercises_position_nonnegative"), Index("ix_exercises_lecture_id", "lecture_id"))

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    lecture_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[ExerciseDifficulty] = mapped_column(Enum(ExerciseDifficulty, name="exercise_difficulty"), nullable=False, default=ExerciseDifficulty.BEGINNER)
    starter_code: Mapped[str | None] = mapped_column(Text)
    expected_output: Mapped[str | None] = mapped_column(Text)
    evaluation_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    lecture: Mapped["Lecture"] = relationship(back_populates="exercises")
