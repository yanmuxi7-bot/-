from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import analysis_repository, image_repository, ocr_repository, prompt_repository
from app.services.prompt_provider import PromptProvider, PromptProviderInput, get_prompt_provider


def _to_response_data(prompt_result) -> dict:
    return {
        "id": prompt_result.id,
        "image_id": prompt_result.image_id,
        "prompt_type": prompt_result.prompt_type,
        "content": prompt_result.content,
        "source_snapshot": prompt_result.source_snapshot,
        "created_at": prompt_result.created_at,
        "updated_at": prompt_result.updated_at,
    }


def generate_prompts(
    db: Session,
    image_id: UUID,
    provider: PromptProvider | None = None,
) -> tuple[list[dict], int]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    ocr_result = ocr_repository.get_ocr_result_by_image_id(db, image_id)
    analysis_result = analysis_repository.get_analysis_result_by_image_id(db, image_id)
    active_provider = provider or get_prompt_provider()
    provider_results = active_provider.generate(
        PromptProviderInput(
            image=image,
            ocr_result=ocr_result,
            analysis_result=analysis_result,
        )
    )

    saved_results = [
        prompt_repository.upsert_prompt_result(
            db,
            image_id=image_id,
            prompt_type=result.prompt_type,
            content=result.content,
            source_snapshot=result.source_snapshot,
        )
        for result in provider_results
    ]
    return [_to_response_data(result) for result in saved_results], len(saved_results)


def list_prompts(db: Session, image_id: UUID) -> tuple[list[dict], int]:
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)

    prompt_results = prompt_repository.list_prompt_results_by_image_id(db, image_id)
    return [_to_response_data(result) for result in prompt_results], len(prompt_results)
