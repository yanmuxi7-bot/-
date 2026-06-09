from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


OCRStatus = Literal["pending", "succeeded", "failed"]


class OCRResponse(BaseModel):
    id: UUID
    image_id: UUID
    text: str
    language: str | None
    status: OCRStatus
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
