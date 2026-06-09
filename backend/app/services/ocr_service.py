from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import image_repository, ocr_repository
from app.services.ocr_provider import OCRProvider, get_ocr_provider


def _to_response_data(ocr_result) -> dict:
    return {
        "id": ocr_result.id,
        "image_id": ocr_result.image_id,
        "text": ocr_result.text,
        "language": ocr_result.language,
        "status": ocr_result.status,
        "error_message": ocr_result.error_message,
        "created_at": ocr_result.created_at,
        "updated_at": ocr_result.updated_at,
    }


def run_ocr(
    db: Session,
    image_id: UUID,
    provider: OCRProvider | None = None,
) -> dict:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    ocr_result = ocr_repository.get_ocr_result_by_image_id(db, image_id)
    if ocr_result is None:
        ocr_result = ocr_repository.create_ocr_result(db, image_id=image_id)
    else:
        ocr_result = ocr_repository.mark_ocr_pending(db, ocr_result)

    active_provider = provider or get_ocr_provider()
    try:
        provider_result = active_provider.extract_text(image)
    except Exception as exc:
        failed_result = ocr_repository.mark_ocr_failed(
            db,
            ocr_result,
            error_message=str(exc) or "OCR failed",
        )
        return _to_response_data(failed_result)

    succeeded_result = ocr_repository.mark_ocr_succeeded(
        db,
        ocr_result,
        text=provider_result.text,
        language=provider_result.language,
    )
    return _to_response_data(succeeded_result)


def get_ocr_result(db: Session, image_id: UUID) -> dict:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    ocr_result = ocr_repository.get_ocr_result_by_image_id(db, image_id)
    if ocr_result is None:
        raise AppError("OCR result not found", status_code=status.HTTP_404_NOT_FOUND)

    return _to_response_data(ocr_result)
