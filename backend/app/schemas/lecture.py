import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LectureCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    slug: str | None = Field(default=None, max_length=255)
    description: str | None = None
    video_url: str | None = Field(default=None, max_length=2048)
    duration_seconds: int | None = Field(default=None, ge=0)
    position: int = Field(ge=0)
    is_preview: bool = False


class LectureRead(LectureCreate):
    id: uuid.UUID
    module_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
