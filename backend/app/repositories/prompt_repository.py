from typing import Any
from uuid import UUID

from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.models import PromptResult


def list_prompt_results_by_image_id(db: Session, image_id: UUID) -> list[PromptResult]:
    prompt_type_order = case(
        (PromptResult.prompt_type == "text_to_image_prompt", 1),
        (PromptResult.prompt_type == "video_prompt", 2),
        (PromptResult.prompt_type == "creative_brief", 3),
        else_=99,
    )
    statement = (
        select(PromptResult)
        .where(PromptResult.image_id == image_id)
        .order_by(prompt_type_order.asc(), PromptResult.created_at.asc())
    )
    return list(db.scalars(statement).all())


def get_prompt_result_by_image_id_and_type(
    db: Session,
    image_id: UUID,
    prompt_type: str,
) -> PromptResult | None:
    statement = select(PromptResult).where(
        PromptResult.image_id == image_id,
        PromptResult.prompt_type == prompt_type,
    )
    return db.scalars(statement).one_or_none()


def upsert_prompt_result(
    db: Session,
    image_id: UUID,
    *,
    prompt_type: str,
    content: str,
    source_snapshot: dict[str, Any] | None,
) -> PromptResult:
    prompt_result = get_prompt_result_by_image_id_and_type(
        db,
        image_id=image_id,
        prompt_type=prompt_type,
    )
    if prompt_result is None:
        prompt_result = PromptResult(
            image_id=image_id,
            prompt_type=prompt_type,
            content=content,
            source_snapshot=source_snapshot,
        )
        db.add(prompt_result)
    else:
        prompt_result.content = content
        prompt_result.source_snapshot = source_snapshot

    db.commit()
    db.refresh(prompt_result)
    return prompt_result
