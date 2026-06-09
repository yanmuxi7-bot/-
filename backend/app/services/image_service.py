import mimetypes
from uuid import UUID

from fastapi import Request, status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import image_repository
from app.schemas.image import ImageCreate, ImageUpdate
from app.services import project_service
from app.services.multipart_parser import parse_image_upload_request
from app.storage.local_image_storage import store_project_image


def _guess_mime_type(filename: str) -> str:
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type or "application/octet-stream"


def _to_response_data(image) -> dict:
    ocr_result = image.ocr_result
    analysis_result = image.analysis_result
    prompt_results = sorted(image.prompt_results, key=lambda result: result.prompt_type)
    tags = sorted(image.tags, key=lambda tag: tag.created_at)
    return {
        "id": image.id,
        "project_id": image.project_id,
        "filename": image.original_filename,
        "url": image.storage_path,
        "mime_type": image.mime_type,
        "width": image.width,
        "height": image.height,
        "size_bytes": image.size_bytes,
        "review_status": image.review_status,
        "favorite": image.favorite,
        "created_at": image.created_at,
        "ocr": (
            {
                "id": ocr_result.id,
                "image_id": ocr_result.image_id,
                "text": ocr_result.text,
                "language": ocr_result.language,
                "status": ocr_result.status,
                "error_message": ocr_result.error_message,
                "created_at": ocr_result.created_at,
                "updated_at": ocr_result.updated_at,
            }
            if ocr_result
            else None
        ),
        "analysis": (
            {
                "id": analysis_result.id,
                "image_id": analysis_result.image_id,
                "status": analysis_result.status,
                "summary": analysis_result.summary,
                "hook": analysis_result.hook,
                "selling_points": analysis_result.selling_points or [],
                "pain_points": analysis_result.pain_points or [],
                "audience": analysis_result.audience,
                "visual_elements": analysis_result.visual_elements or [],
                "copywriting": analysis_result.copywriting,
                "call_to_action": analysis_result.call_to_action,
                "language": analysis_result.language,
                "raw_result": analysis_result.raw_result,
                "error_message": analysis_result.error_message,
                "created_at": analysis_result.created_at,
                "updated_at": analysis_result.updated_at,
            }
            if analysis_result
            else None
        ),
        "prompts": [
            {
                "id": prompt_result.id,
                "image_id": prompt_result.image_id,
                "prompt_type": prompt_result.prompt_type,
                "content": prompt_result.content,
                "source_snapshot": prompt_result.source_snapshot,
                "created_at": prompt_result.created_at,
                "updated_at": prompt_result.updated_at,
            }
            for prompt_result in prompt_results
        ],
        "tags": [
            {
                "id": tag.id,
                "name": tag.name,
                "category": tag.category,
                "color": tag.color,
                "created_at": tag.created_at,
            }
            for tag in tags
        ],
    }


def create_image(db: Session, project_id: UUID, data: ImageCreate) -> dict:
    project_service.get_project(db, project_id)
    image = image_repository.create_image(
        db,
        project_id=project_id,
        data=data,
        mime_type=_guess_mime_type(data.filename),
    )
    return _to_response_data(image)


async def upload_image(db: Session, project_id: UUID, request: Request) -> dict:
    project = project_service.get_project(db, project_id)
    upload = await parse_image_upload_request(request)
    stored_image = store_project_image(
        project_id=project_id,
        file=upload.file,
        filename=upload.filename,
    )
    image = image_repository.create_uploaded_image(
        db,
        project_id=project_id,
        original_filename=stored_image.original_filename,
        file_url=stored_image.file_url,
        mime_type=stored_image.mime_type,
        width=stored_image.width,
        height=stored_image.height,
        size_bytes=stored_image.size_bytes,
        checksum=stored_image.checksum,
    )
    _run_auto_processing(
        db,
        image_id=image.id,
        auto_ocr=upload.auto_ocr if upload.auto_ocr is not None else project.default_auto_ocr,
        auto_analyze=(
            upload.auto_analyze if upload.auto_analyze is not None else project.default_auto_analyze
        ),
        auto_prompt=upload.auto_prompt if upload.auto_prompt is not None else project.default_auto_prompt,
        auto_tag=upload.auto_tag if upload.auto_tag is not None else project.default_auto_tag,
    )
    db.expire_all()
    refreshed_image = image_repository.get_image(db, image.id)
    return _to_response_data(refreshed_image or image)


def _run_auto_processing(
    db: Session,
    *,
    image_id: UUID,
    auto_ocr: bool,
    auto_analyze: bool,
    auto_prompt: bool,
    auto_tag: bool,
) -> None:
    if auto_ocr:
        try:
            from app.services.ocr_service import run_ocr

            run_ocr(db, image_id)
        except Exception:
            pass

    if auto_analyze:
        try:
            from app.services.analysis_service import run_analysis

            run_analysis(db, image_id)
        except Exception:
            pass

    if auto_prompt:
        try:
            from app.services.prompt_service import generate_prompts

            generate_prompts(db, image_id)
        except Exception:
            pass

    if auto_tag:
        try:
            from app.services.tag_service import suggest_image_tags

            suggest_image_tags(db, image_id)
        except Exception:
            pass


def list_images(db: Session, project_id: UUID, skip: int = 0, limit: int = 50):
    project_service.get_project(db, project_id)
    images = image_repository.list_images(db, project_id=project_id, skip=skip, limit=limit)
    total = image_repository.count_images(db, project_id=project_id)
    return [_to_response_data(image) for image in images], total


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
):
    if project_id is not None:
        project_service.get_project(db, project_id)
    images = image_repository.search_images(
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
    total = image_repository.count_search_images(
        db,
        project_id=project_id,
        tag=tag,
        filename=filename,
        text=text,
        review_status=review_status,
        favorite=favorite,
    )
    return [_to_response_data(image) for image in images], total


def update_image(db: Session, image_id: UUID, data: ImageUpdate) -> dict:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)
    image = image_repository.update_image(db, image, data)
    db.expire_all()
    refreshed_image = image_repository.get_image(db, image_id)
    return _to_response_data(refreshed_image or image)


def get_image(db: Session, image_id: UUID) -> dict:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)
    return _to_response_data(image)
