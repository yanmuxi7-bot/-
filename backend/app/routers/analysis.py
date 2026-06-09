from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analysis import AnalysisResponse
from app.services import analysis_service


router = APIRouter(tags=["analysis"])


@router.post("/images/{image_id}/analyze", response_model=AnalysisResponse)
def run_image_analysis(image_id: UUID, db: Session = Depends(get_db)) -> AnalysisResponse:
    return analysis_service.run_analysis(db, image_id)


@router.get("/images/{image_id}/analysis", response_model=AnalysisResponse)
def get_image_analysis(image_id: UUID, db: Session = Depends(get_db)) -> AnalysisResponse:
    return analysis_service.get_analysis_result(db, image_id)
