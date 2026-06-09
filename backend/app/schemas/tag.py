from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    category: str | None = Field(default=None, max_length=60)
    color: str | None = Field(default=None, max_length=20)


class TagResponse(BaseModel):
    id: UUID
    name: str
    category: str | None
    color: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TagListResponse(BaseModel):
    items: list[TagResponse]
    total: int
