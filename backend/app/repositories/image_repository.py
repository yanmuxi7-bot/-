from uuid import UUID

from sqlalchemy import String, cast, exists, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import AnalysisResult, Image, OCRResult, PromptResult, Tag, image_tags
from app.schemas.image import ImageCreate, ImageUpdate


def create_image(db: Session, project_id: UUID, data: ImageCreate, mime_type: str) -> Image:
    image = Image(
        project_id=project_id,
        original_filename=data.filename,
        storage_provider="url",
        storage_path=data.url,
        mime_type=mime_type,
        width=data.width,
        height=data.height,
        size_bytes=0,
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def create_uploaded_image(
    db: Session,
    project_id: UUID,
    *,
    original_filename: str,
    file_url: str,
    mime_type: str,
    width: int,
    height: int,
    size_bytes: int,
    checksum: str,
) -> Image:
    image = Image(
        project_id=project_id,
        original_filename=original_filename,
        storage_provider="local",
        storage_path=file_url,
        mime_type=mime_type,
        width=width,
        height=height,
        size_bytes=size_bytes,
        checksum=checksum,
    )
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


def list_images(db: Session, project_id: UUID, skip: int = 0, limit: int = 50) -> list[Image]:
    statement = (
        select(Image)
        .options(
            selectinload(Image.ocr_result),
            selectinload(Image.analysis_result),
            selectinload(Image.prompt_results),
            selectinload(Image.tags),
        )
        .where(Image.project_id == project_id)
        .order_by(Image.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def count_images(db: Session, project_id: UUID) -> int:
    statement = select(func.count()).select_from(Image).where(Image.project_id == project_id)
    return int(db.scalar(statement) or 0)


def list_processing_candidates(
    db: Session,
    *,
    project_id: UUID,
    review_status: str | None = None,
    favorite: bool | None = None,
    limit: int = 50,
) -> list[Image]:
    filters = [Image.project_id == project_id]
    if review_status:
        filters.append(Image.review_status == review_status)
    if favorite is not None:
        filters.append(Image.favorite == favorite)

    statement = (
        select(Image)
        .options(
            selectinload(Image.ocr_result),
            selectinload(Image.analysis_result),
            selectinload(Image.prompt_results),
            selectinload(Image.tags),
        )
        .where(*filters)
        .order_by(Image.created_at.desc())
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def list_images_by_ids(db: Session, image_ids: list[UUID]) -> list[Image]:
    if not image_ids:
        return []

    statement = (
        select(Image)
        .options(
            selectinload(Image.ocr_result),
            selectinload(Image.analysis_result),
            selectinload(Image.prompt_results),
            selectinload(Image.tags),
        )
        .where(Image.id.in_(image_ids))
        .order_by(Image.created_at.desc())
    )
    return list(db.scalars(statement).all())


def get_image(db: Session, image_id: UUID) -> Image | None:
    statement = (
        select(Image)
        .options(
            selectinload(Image.ocr_result),
            selectinload(Image.analysis_result),
            selectinload(Image.prompt_results),
            selectinload(Image.tags),
        )
        .where(Image.id == image_id)
    )
    return db.scalars(statement).one_or_none()


def update_image(db: Session, image: Image, data: ImageUpdate) -> Image:
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(image, field, value)
    db.commit()
    db.refresh(image)
    return image


def _search_filters(
    *,
    project_id: UUID | None,
    tag: str | None,
    filename: str | None,
    text: str | None,
    review_status: str | None,
    favorite: bool | None,
):
    filters = []
    if project_id is not None:
        filters.append(Image.project_id == project_id)

    normalized_review_status = review_status.strip() if review_status else ""
    if normalized_review_status:
        filters.append(Image.review_status == normalized_review_status)

    if favorite is not None:
        filters.append(Image.favorite == favorite)

    normalized_filename = filename.strip() if filename else ""
    if normalized_filename:
        filters.append(Image.original_filename.ilike(f"%{normalized_filename}%"))

    normalized_tag = tag.strip() if tag else ""
    if normalized_tag:
        filters.append(
            exists(
                select(1)
                .select_from(image_tags.join(Tag, image_tags.c.tag_id == Tag.id))
                .where(
                    image_tags.c.image_id == Image.id,
                    func.lower(Tag.name) == normalized_tag.lower(),
                )
            )
        )

    normalized_text = text.strip() if text else ""
    if normalized_text:
        pattern = f"%{normalized_text}%"
        filters.append(
            or_(
                Image.original_filename.ilike(pattern),
                exists(
                    select(1).where(
                        OCRResult.image_id == Image.id,
                        OCRResult.text.ilike(pattern),
                    )
                ),
                exists(
                    select(1).where(
                        AnalysisResult.image_id == Image.id,
                        or_(
                            AnalysisResult.summary.ilike(pattern),
                            AnalysisResult.hook.ilike(pattern),
                            cast(AnalysisResult.selling_points, String).ilike(pattern),
                        ),
                    )
                ),
                exists(
                    select(1).where(
                        PromptResult.image_id == Image.id,
                        PromptResult.content.ilike(pattern),
                    )
                ),
            )
        )

    return filters


def search_images(
    db: Session,
    *,
    project_id: UUID | None = None,
    tag: str | None = None,
    filename: str | None = None,
    text: str | None = None,
    review_status: str | None = None,
    favorite: bool | None = None,
    offset: int = 0,
    limit: int = 50,
) -> list[Image]:
    filters = _search_filters(
        project_id=project_id,
        tag=tag,
        filename=filename,
        text=text,
        review_status=review_status,
        favorite=favorite,
    )
    statement = (
        select(Image)
        .options(
            selectinload(Image.ocr_result),
            selectinload(Image.analysis_result),
            selectinload(Image.prompt_results),
            selectinload(Image.tags),
        )
        .where(*filters)
        .order_by(Image.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def count_search_images(
    db: Session,
    *,
    project_id: UUID | None = None,
    tag: str | None = None,
    filename: str | None = None,
    text: str | None = None,
    review_status: str | None = None,
    favorite: bool | None = None,
) -> int:
    filters = _search_filters(
        project_id=project_id,
        tag=tag,
        filename=filename,
        text=text,
        review_status=review_status,
        favorite=favorite,
    )
    statement = select(func.count()).select_from(Image).where(*filters)
    return int(db.scalar(statement) or 0)
