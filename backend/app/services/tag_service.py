from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import (
    analysis_repository,
    image_repository,
    ocr_repository,
    prompt_repository,
    tag_repository,
)
from app.schemas.tag import TagCreate
from app.services.tag_provider import TagProvider, TagProviderInput, get_tag_provider


def _to_response_data(tag) -> dict:
    return {
        "id": tag.id,
        "name": tag.name,
        "category": tag.category,
        "color": tag.color,
        "created_at": tag.created_at,
    }


def _normalize_create_payload(data: TagCreate) -> TagCreate:
    name = tag_repository.normalize_tag_name(data.name)
    if not name:
        raise AppError("Tag name is required", status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)
    return TagCreate(
        name=name,
        category=data.category.strip() if data.category else None,
        color=data.color.strip() if data.color else None,
    )


def create_tag(db: Session, data: TagCreate) -> dict:
    normalized_data = _normalize_create_payload(data)
    tag = tag_repository.get_or_create_tag(db, normalized_data)
    return _to_response_data(tag)


def list_tags(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[dict], int]:
    tags = tag_repository.list_tags(db, skip=skip, limit=limit)
    total = tag_repository.count_tags(db)
    return [_to_response_data(tag) for tag in tags], total


def list_image_tags(db: Session, image_id: UUID) -> tuple[list[dict], int]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)
    tags = sorted(image.tags, key=lambda tag: tag.created_at)
    return [_to_response_data(tag) for tag in tags], len(tags)


def add_image_tag(db: Session, image_id: UUID, data: TagCreate) -> dict:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    tag = tag_repository.get_or_create_tag(db, _normalize_create_payload(data))
    tag_repository.bind_tag_to_image(db, image, tag)
    return _to_response_data(tag)


def remove_image_tag(db: Session, image_id: UUID, tag_id: UUID) -> None:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    tag = tag_repository.get_tag(db, tag_id)
    if tag is None:
        raise AppError("Tag not found", status_code=status.HTTP_404_NOT_FOUND)

    tag_repository.unbind_tag_from_image(db, image, tag)


def suggest_image_tags(
    db: Session,
    image_id: UUID,
    provider: TagProvider | None = None,
) -> tuple[list[dict], int]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    active_provider = provider or get_tag_provider()
    suggestions = active_provider.suggest(
        TagProviderInput(
            image=image,
            ocr_result=ocr_repository.get_ocr_result_by_image_id(db, image_id),
            analysis_result=analysis_repository.get_analysis_result_by_image_id(db, image_id),
            prompt_results=prompt_repository.list_prompt_results_by_image_id(db, image_id),
        )
    )
    saved_tags = [
        tag_repository.bind_tag_to_image(
            db,
            image,
            tag_repository.get_or_create_tag(
                db,
                TagCreate(
                    name=suggestion.name,
                    category=suggestion.category,
                    color=suggestion.color,
                ),
            ),
        )
        for suggestion in suggestions
    ]
    saved_tags = sorted(saved_tags, key=lambda tag: tag.created_at)
    return [_to_response_data(tag) for tag in saved_tags], len(saved_tags)
