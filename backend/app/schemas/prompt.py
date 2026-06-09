from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


PromptType = Literal["text_to_image_prompt", "video_prompt", "creative_brief"]


class PromptResponse(BaseModel):
    id: UUID
    image_id: UUID
    prompt_type: PromptType
    content: str
    source_snapshot: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PromptListResponse(BaseModel):
    items: list[PromptResponse]
    total: int
