from uuid import UUID

from fastapi import status
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.repositories import image_repository, project_repository
from app.schemas.project import (
    ProjectCreate,
    ProjectProcessRequest,
    ProjectProcessSelectedRequest,
    ProjectUpdate,
)
from app.services import analysis_service, ocr_service, prompt_service, tag_service


def create_project(db: Session, data: ProjectCreate):
    return project_repository.create_project(db, data)


def list_projects(db: Session, skip: int = 0, limit: int = 50):
    items = project_repository.list_projects(db, skip=skip, limit=limit)
    total = project_repository.count_projects(db)
    return items, total


def get_project(db: Session, project_id: UUID):
    project = project_repository.get_project(db, project_id)
    if project is None:
        raise AppError("Project not found", status_code=status.HTTP_404_NOT_FOUND)
    return project


def update_project(db: Session, project_id: UUID, data: ProjectUpdate):
    project = get_project(db, project_id)
    return project_repository.update_project(db, project, data)


def get_project_stats(db: Session, project_id: UUID):
    get_project(db, project_id)
    return project_repository.get_project_stats(db, project_id)


def process_project_images(db: Session, project_id: UUID, data: ProjectProcessRequest) -> dict:
    get_project(db, project_id)
    candidates = image_repository.list_processing_candidates(
        db,
        project_id=project_id,
        review_status=data.review_status,
        favorite=data.favorite,
        limit=data.limit,
    )
    return _process_images(
        db,
        project_id=project_id,
        candidates=candidates,
        run_ocr=data.run_ocr,
        run_analyze=data.run_analyze,
        run_prompt=data.run_prompt,
        run_tag=data.run_tag,
        only_missing=data.only_missing,
    )


def process_selected_project_images(
    db: Session,
    project_id: UUID,
    data: ProjectProcessSelectedRequest,
) -> dict:
    get_project(db, project_id)
    requested_ids = list(dict.fromkeys(data.image_ids))
    candidates = image_repository.list_images_by_ids(db, requested_ids)
    images_by_id = {image.id: image for image in candidates}
    missing_ids = [image_id for image_id in requested_ids if image_id not in images_by_id]
    wrong_project_ids = [
        image.id for image in candidates if image.project_id != project_id
    ]

    if missing_ids:
        raise AppError(
            f"Images not found: {', '.join(str(image_id) for image_id in missing_ids)}",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    if wrong_project_ids:
        raise AppError(
            "Some images do not belong to this project: "
            + ", ".join(str(image_id) for image_id in wrong_project_ids),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    ordered_candidates = [images_by_id[image_id] for image_id in requested_ids]
    return _process_images(
        db,
        project_id=project_id,
        candidates=ordered_candidates,
        run_ocr=data.run_ocr,
        run_analyze=data.run_analyze,
        run_prompt=data.run_prompt,
        run_tag=data.run_tag,
        only_missing=data.only_missing,
    )


def _process_images(
    db: Session,
    *,
    project_id: UUID,
    candidates,
    run_ocr: bool,
    run_analyze: bool,
    run_prompt: bool,
    run_tag: bool,
    only_missing: bool,
) -> dict:
    result = {
        "project_id": project_id,
        "total_candidates": len(candidates),
        "processed": len(candidates),
        "ocr": _step_stats(),
        "analysis": _step_stats(),
        "prompts": _step_stats(),
        "tags": _step_stats(),
        "errors": [],
    }

    for image in candidates:
        image_id = image.id
        if run_ocr:
            _run_step(
                db,
                result,
                image_id=image_id,
                step="ocr",
                should_skip=lambda refreshed_image: _has_succeeded_ocr(refreshed_image),
                only_missing=only_missing,
                runner=lambda: ocr_service.run_ocr(db, image_id),
                success_checker=lambda response: response.get("status") == "succeeded",
            )

        if run_analyze:
            _run_step(
                db,
                result,
                image_id=image_id,
                step="analysis",
                should_skip=lambda refreshed_image: _has_succeeded_analysis(refreshed_image),
                only_missing=only_missing,
                runner=lambda: analysis_service.run_analysis(db, image_id),
                success_checker=lambda response: response.get("status") == "succeeded",
            )

        if run_prompt:
            _run_step(
                db,
                result,
                image_id=image_id,
                step="prompts",
                should_skip=lambda refreshed_image: bool(refreshed_image.prompt_results),
                only_missing=only_missing,
                runner=lambda: _prompt_runner(db, image_id),
                success_checker=lambda response: response.get("total", 0) > 0,
            )

        if run_tag:
            _run_step(
                db,
                result,
                image_id=image_id,
                step="tags",
                should_skip=lambda refreshed_image: bool(refreshed_image.tags),
                only_missing=only_missing,
                runner=lambda: _tag_runner(db, image_id),
                success_checker=lambda response: response.get("total", 0) > 0,
            )

    return result


def _step_stats() -> dict[str, int]:
    return {"succeeded": 0, "failed": 0, "skipped": 0}


def _refresh_image(db: Session, image_id: UUID):
    db.expire_all()
    image = image_repository.get_image(db, image_id)
    if image is None:
        raise AppError("Image not found", status_code=status.HTTP_404_NOT_FOUND)
    return image


def _has_succeeded_ocr(image) -> bool:
    return image.ocr_result is not None and image.ocr_result.status == "succeeded"


def _has_succeeded_analysis(image) -> bool:
    return image.analysis_result is not None and image.analysis_result.status == "succeeded"


def _prompt_runner(db: Session, image_id: UUID) -> dict:
    _, total = prompt_service.generate_prompts(db, image_id)
    return {"total": total}


def _tag_runner(db: Session, image_id: UUID) -> dict:
    _, total = tag_service.suggest_image_tags(db, image_id)
    return {"total": total}


def _run_step(
    db: Session,
    result: dict,
    *,
    image_id: UUID,
    step: str,
    should_skip,
    only_missing: bool,
    runner,
    success_checker,
) -> None:
    try:
        image = _refresh_image(db, image_id)
        if only_missing and should_skip(image):
            result[step]["skipped"] += 1
            return

        response = runner()
        if success_checker(response):
            result[step]["succeeded"] += 1
        else:
            result[step]["failed"] += 1
            result["errors"].append(
                {
                    "image_id": image_id,
                    "step": step,
                    "message": response.get("error_message") or f"{step} failed",
                }
            )
    except Exception as exc:
        result[step]["failed"] += 1
        result["errors"].append(
            {
                "image_id": image_id,
                "step": step,
                "message": str(exc) or f"{step} failed",
            }
        )
