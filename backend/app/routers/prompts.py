from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.prompt import PromptListResponse
from app.services import prompt_service


router = APIRouter(tags=["prompts"])


@router.post("/images/{image_id}/prompts", response_model=PromptListResponse)
def generate_image_prompts(image_id: UUID, db: Session = Depends(get_db)) -> PromptListResponse:
    items, total = prompt_service.generate_prompts(db, image_id)
    return PromptListResponse(items=items, total=total)


@router.get("/images/{image_id}/prompts", response_model=PromptListResponse)
def list_image_prompts(image_id: UUID, db: Session = Depends(get_db)) -> PromptListResponse:
    items, total = prompt_service.list_prompts(db, image_id)
    return PromptListResponse(items=items, total=total)
