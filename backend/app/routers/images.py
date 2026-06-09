from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.image import ImageCreate, ImageListResponse, ImageResponse, ImageUpdate, ReviewStatus
from app.services import image_service
from app.services import export_service


router = APIRouter(tags=["images"])


@router.post(
    "/projects/{project_id}/images",
    response_model=ImageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project_image(
    project_id: UUID,
    payload: ImageCreate,
    db: Session = Depends(get_db),
) -> ImageResponse:
    return image_service.create_image(db, project_id, payload)


@router.post(
    "/projects/{project_id}/images/upload",
    response_model=ImageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_project_image(
    project_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
) -> ImageResponse:
    return await image_service.upload_image(db, project_id=project_id, request=request)


@router.get("/projects/{project_id}/images", response_model=ImageListResponse)
def list_project_images(
    project_id: UUID,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
) -> ImageListResponse:
    items, total = image_service.list_images(db, project_id=project_id, skip=skip, limit=limit)
    return ImageListResponse(items=items, total=total)


@router.get("/images/search", response_model=ImageListResponse)
def search_images(
    project_id: UUID | None = Query(default=None),
    tag: str | None = Query(default=None, min_length=1),
    filename: str | None = Query(default=None, min_length=1),
    text: str | None = Query(default=None, min_length=1),
    review_status: ReviewStatus | None = Query(default=None),
    favorite: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ImageListResponse:
    items, total = image_service.search_images(
        db,
        project_id=project_id,
        tag=tag,
        filename=filename,
        text=text,
        review_status=review_status,
        favorite=favorite,
        offset=offset,
        limit=limit,
    )
    return ImageListResponse(items=items, total=total)


@router.get("/images/{image_id}/export")
def export_image(
    image_id: UUID,
    format: str = Query(default="markdown", pattern="^(markdown|json)$"),
    db: Session = Depends(get_db),
):
    exported = export_service.export_image(db, image_id=image_id, export_format=format)
    if format == "markdown":
        return Response(content=exported, media_type="text/markdown; charset=utf-8")
    return exported


@router.patch("/images/{image_id}", response_model=ImageResponse)
def update_image(
    image_id: UUID,
    payload: ImageUpdate,
    db: Session = Depends(get_db),
) -> ImageResponse:
    return image_service.update_image(db, image_id, payload)


@router.get("/images/{image_id}", response_model=ImageResponse)
def get_image(image_id: UUID, db: Session = Depends(get_db)) -> ImageResponse:
    return image_service.get_image(db, image_id)
