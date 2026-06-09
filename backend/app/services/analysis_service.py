from typing import Any
from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import analysis_repository, image_repository, ocr_repository
from app.services.analysis_provider import AnalysisProvider, AnalysisProviderError, get_analysis_provider


def _to_response_data(analysis_result) -> dict[str, Any]:
    return {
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


def run_analysis(
    db: Session,
    image_id: UUID,
    provider: AnalysisProvider | None = None,
) -> dict[str, Any]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    analysis_result = analysis_repository.get_analysis_result_by_image_id(db, image_id)
    if analysis_result is None:
        analysis_result = analysis_repository.create_analysis_result(db, image_id=image_id)
    else:
        analysis_result = analysis_repository.mark_analysis_pending(db, analysis_result)

    ocr_result = ocr_repository.get_ocr_result_by_image_id(db, image_id)
    try:
        active_provider = provider or get_analysis_provider()
        provider_result = active_provider.analyze(image, ocr_result)
    except AnalysisProviderError as exc:
        failed_result = analysis_repository.mark_analysis_failed(
            db,
            analysis_result,
            error_message=str(exc) or "Analysis failed",
            raw_result=exc.raw_result,
        )
        return _to_response_data(failed_result)
    except Exception as exc:
        failed_result = analysis_repository.mark_analysis_failed(
            db,
            analysis_result,
            error_message=str(exc) or "Analysis failed",
        )
        return _to_response_data(failed_result)

    succeeded_result = analysis_repository.mark_analysis_succeeded(
        db,
        analysis_result,
        summary=provider_result.summary,
        hook=provider_result.hook,
        selling_points=provider_result.selling_points,
        pain_points=provider_result.pain_points,
        audience=provider_result.audience,
        visual_elements=provider_result.visual_elements,
        copywriting=provider_result.copywriting,
        call_to_action=provider_result.call_to_action,
        language=provider_result.language,
        raw_result=provider_result.raw_result,
    )
    return _to_response_data(succeeded_result)


def get_analysis_result(db: Session, image_id: UUID) -> dict[str, Any]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    analysis_result = analysis_repository.get_analysis_result_by_image_id(db, image_id)
    if analysis_result is None:
        raise AppError("Analysis result not found", status_code=status.HTTP_404_NOT_FOUND)

    return _to_response_data(analysis_result)
