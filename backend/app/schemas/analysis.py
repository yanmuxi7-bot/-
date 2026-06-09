from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


AnalysisStatus = Literal["pending", "succeeded", "failed"]


class AnalysisResponse(BaseModel):
    id: UUID
    image_id: UUID
    status: AnalysisStatus
    summary: str
    hook: str | None
    selling_points: list[str]
    pain_points: list[str]
    audience: str | None
    visual_elements: list[str]
    copywriting: str | None
    call_to_action: str | None
    language: str | None
    raw_result: dict[str, Any] | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
