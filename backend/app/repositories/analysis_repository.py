from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.models import AnalysisResult


def get_analysis_result_by_image_id(db: Session, image_id: UUID) -> AnalysisResult | None:
    return db.query(AnalysisResult).filter(AnalysisResult.image_id == image_id).one_or_none()


def create_analysis_result(
    db: Session,
    image_id: UUID,
    *,
    status: str = "pending",
) -> AnalysisResult:
    analysis_result = AnalysisResult(
        image_id=image_id,
        status=status,
        summary="",
        hook=None,
        selling_points=[],
        pain_points=[],
        audience=None,
        visual_elements=[],
        copywriting=None,
        call_to_action=None,
        language=None,
        raw_result=None,
        error_message=None,
    )
    db.add(analysis_result)
    db.commit()
    db.refresh(analysis_result)
    return analysis_result


def mark_analysis_pending(db: Session, analysis_result: AnalysisResult) -> AnalysisResult:
    analysis_result.status = "pending"
    analysis_result.summary = ""
    analysis_result.hook = None
    analysis_result.selling_points = []
    analysis_result.pain_points = []
    analysis_result.audience = None
    analysis_result.visual_elements = []
    analysis_result.copywriting = None
    analysis_result.call_to_action = None
    analysis_result.language = None
    analysis_result.raw_result = None
    analysis_result.error_message = None
    db.commit()
    db.refresh(analysis_result)
    return analysis_result


def mark_analysis_succeeded(
    db: Session,
    analysis_result: AnalysisResult,
    *,
    summary: str,
    hook: str | None,
    selling_points: list[str],
    pain_points: list[str],
    audience: str | None,
    visual_elements: list[str],
    copywriting: str | None,
    call_to_action: str | None,
    language: str | None,
    raw_result: dict[str, Any] | None,
) -> AnalysisResult:
    analysis_result.status = "succeeded"
    analysis_result.summary = summary
    analysis_result.hook = hook
    analysis_result.selling_points = selling_points
    analysis_result.pain_points = pain_points
    analysis_result.audience = audience
    analysis_result.visual_elements = visual_elements
    analysis_result.copywriting = copywriting
    analysis_result.call_to_action = call_to_action
    analysis_result.language = language
    analysis_result.raw_result = raw_result
    analysis_result.error_message = None
    db.commit()
    db.refresh(analysis_result)
    return analysis_result


def mark_analysis_failed(
    db: Session,
    analysis_result: AnalysisResult,
    *,
    error_message: str,
    raw_result: dict[str, Any] | None = None,
) -> AnalysisResult:
    analysis_result.status = "failed"
    analysis_result.summary = ""
    analysis_result.hook = None
    analysis_result.selling_points = []
    analysis_result.pain_points = []
    analysis_result.audience = None
    analysis_result.visual_elements = []
    analysis_result.copywriting = None
    analysis_result.call_to_action = None
    analysis_result.language = None
    analysis_result.raw_result = raw_result
    analysis_result.error_message = error_message
    db.commit()
    db.refresh(analysis_result)
    return analysis_result
