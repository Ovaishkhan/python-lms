import uuid

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class Lecture(TimestampMixin, Base):
    __tablename__ = "lectures"
    __table_args__ = (
        UniqueConstraint("module_id", "position", name="uq_lectures_module_position"),
        CheckConstraint("position >= 0", name="ck_lectures_position_nonnegative"),
        CheckConstraint("duration_seconds IS NULL OR duration_seconds >= 0", name="ck_lectures_duration_nonnegative"),
        Index("ix_lectures_module_id", "module_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    module_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("modules.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    video_url: Mapped[str | None] = mapped_column(String(2048))
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    is_preview: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    module: Mapped["Module"] = relationship(back_populates="lectures")
    exercises: Mapped[list["Exercise"]] = relationship(back_populates="lecture", cascade="all, delete-orphan", passive_deletes=True, order_by="Exercise.position")
    progress_records: Mapped[list["Progress"]] = relationship(back_populates="lecture", passive_deletes=True)
