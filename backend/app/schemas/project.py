from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ReviewStatus = Literal["pending", "analyzed", "adopted", "launched", "discarded"]


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    default_auto_ocr: bool = True
    default_auto_analyze: bool = True
    default_auto_prompt: bool = True
    default_auto_tag: bool = True


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    default_auto_ocr: bool | None = None
    default_auto_analyze: bool | None = None
    default_auto_prompt: bool | None = None
    default_auto_tag: bool | None = None


class ProjectResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    default_auto_ocr: bool
    default_auto_analyze: bool
    default_auto_prompt: bool
    default_auto_tag: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectListResponse(BaseModel):
    items: list[ProjectResponse]
    total: int


class StatusCounts(BaseModel):
    pending: int
    analyzed: int
    adopted: int
    launched: int
    discarded: int


class ProcessingCounts(BaseModel):
    succeeded: int
    failed: int
    missing: int


class PromptCounts(BaseModel):
    has_prompts: int
    missing: int


class TagCounts(BaseModel):
    tagged: int
    untagged: int


class TopTag(BaseModel):
    name: str
    count: int


class ProjectStatsResponse(BaseModel):
    total_images: int
    favorite_images: int
    status_counts: StatusCounts
    ocr_counts: ProcessingCounts
    analysis_counts: ProcessingCounts
    prompt_counts: PromptCounts
    tag_counts: TagCounts
    top_tags: list[TopTag]


class ProjectProcessRequest(BaseModel):
    run_ocr: bool = True
    run_analyze: bool = True
    run_prompt: bool = True
    run_tag: bool = True
    only_missing: bool = True
    review_status: ReviewStatus | None = None
    favorite: bool | None = None
    limit: int = Field(default=50, ge=1, le=200)


class ProjectProcessSelectedRequest(BaseModel):
    image_ids: list[UUID] = Field(min_length=1, max_length=200)
    run_ocr: bool = True
    run_analyze: bool = True
    run_prompt: bool = True
    run_tag: bool = True
    only_missing: bool = True


class ProjectProcessStepStats(BaseModel):
    succeeded: int = 0
    failed: int = 0
    skipped: int = 0


class ProjectProcessError(BaseModel):
    image_id: UUID
    step: str
    message: str


class ProjectProcessResponse(BaseModel):
    project_id: UUID
    total_candidates: int
    processed: int
    ocr: ProjectProcessStepStats
    analysis: ProjectProcessStepStats
    prompts: ProjectProcessStepStats
    tags: ProjectProcessStepStats
    errors: list[ProjectProcessError] = Field(default_factory=list)
