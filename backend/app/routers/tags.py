from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.tag import TagCreate, TagListResponse, TagResponse
from app.services import tag_service


router = APIRouter(tags=["tags"])


@router.post("/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)) -> TagResponse:
    return tag_service.create_tag(db, payload)


@router.get("/tags", response_model=TagListResponse)
def list_tags(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
) -> TagListResponse:
    items, total = tag_service.list_tags(db, skip=skip, limit=limit)
    return TagListResponse(items=items, total=total)


@router.post("/images/{image_id}/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def add_image_tag(
    image_id: UUID,
    payload: TagCreate,
    db: Session = Depends(get_db),
) -> TagResponse:
    return tag_service.add_image_tag(db, image_id=image_id, data=payload)


@router.get("/images/{image_id}/tags", response_model=TagListResponse)
def list_image_tags(image_id: UUID, db: Session = Depends(get_db)) -> TagListResponse:
    items, total = tag_service.list_image_tags(db, image_id)
    return TagListResponse(items=items, total=total)


@router.delete("/images/{image_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_image_tag(
    image_id: UUID,
    tag_id: UUID,
    db: Session = Depends(get_db),
) -> Response:
    tag_service.remove_image_tag(db, image_id=image_id, tag_id=tag_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/images/{image_id}/tags/suggest", response_model=TagListResponse)
def suggest_image_tags(image_id: UUID, db: Session = Depends(get_db)) -> TagListResponse:
    items, total = tag_service.suggest_image_tags(db, image_id)
    return TagListResponse(items=items, total=total)
