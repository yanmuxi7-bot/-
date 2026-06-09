from uuid import UUID

from sqlalchemy.orm import Session

from app.models import OCRResult


def get_ocr_result_by_image_id(db: Session, image_id: UUID) -> OCRResult | None:
    return db.query(OCRResult).filter(OCRResult.image_id == image_id).one_or_none()


def create_ocr_result(db: Session, image_id: UUID, *, status: str = "pending") -> OCRResult:
    ocr_result = OCRResult(
        image_id=image_id,
        text="",
        language=None,
        status=status,
        error_message=None,
    )
    db.add(ocr_result)
    db.commit()
    db.refresh(ocr_result)
    return ocr_result


def mark_ocr_pending(db: Session, ocr_result: OCRResult) -> OCRResult:
    ocr_result.text = ""
    ocr_result.language = None
    ocr_result.status = "pending"
    ocr_result.error_message = None
    db.commit()
    db.refresh(ocr_result)
    return ocr_result


def mark_ocr_succeeded(
    db: Session,
    ocr_result: OCRResult,
    *,
    text: str,
    language: str | None,
) -> OCRResult:
    ocr_result.text = text
    ocr_result.language = language
    ocr_result.status = "succeeded"
    ocr_result.error_message = None
    db.commit()
    db.refresh(ocr_result)
    return ocr_result


def mark_ocr_failed(db: Session, ocr_result: OCRResult, *, error_message: str) -> OCRResult:
    ocr_result.text = ""
    ocr_result.language = None
    ocr_result.status = "failed"
    ocr_result.error_message = error_message
    db.commit()
    db.refresh(ocr_result)
    return ocr_result
