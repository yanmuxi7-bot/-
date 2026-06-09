from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.ocr import OCRResponse
from app.services import ocr_service


router = APIRouter(tags=["ocr"])


@router.post("/images/{image_id}/ocr", response_model=OCRResponse)
def run_image_ocr(image_id: UUID, db: Session = Depends(get_db)) -> OCRResponse:
    return ocr_service.run_ocr(db, image_id)


@router.get("/images/{image_id}/ocr", response_model=OCRResponse)
def get_image_ocr(image_id: UUID, db: Session = Depends(get_db)) -> OCRResponse:
    return ocr_service.get_ocr_result(db, image_id)
