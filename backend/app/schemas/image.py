from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.analysis import AnalysisResponse
from app.schemas.ocr import OCRResponse
from app.schemas.prompt import PromptResponse
from app.schemas.tag import TagResponse


ReviewStatus = Literal["pending", "analyzed", "adopted", "launched", "discarded"]


class ImageCreate(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    url: str = Field(min_length=1)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)


class ImageResponse(BaseModel):
    id: UUID
    project_id: UUID
    filename: str
    url: str
    mime_type: str
    width: int | None
    height: int | None
    size_bytes: int
    review_status: ReviewStatus
    favorite: bool
    created_at: datetime
    ocr: OCRResponse | None = None
    analysis: AnalysisResponse | None = None
    prompts: list[PromptResponse] = Field(default_factory=list)
    tags: list[TagResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ImageListResponse(BaseModel):
    items: list[ImageResponse]
    total: int


class ImageUpdate(BaseModel):
    review_status: ReviewStatus | None = None
    favorite: bool | None = None
