from uuid import UUID

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.models import AnalysisResult, Image, OCRResult, Project, PromptResult, Tag, image_tags
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_project(db: Session, data: ProjectCreate) -> Project:
    project = Project(
        name=data.name,
        description=data.description,
        default_auto_ocr=data.default_auto_ocr,
        default_auto_analyze=data.default_auto_analyze,
        default_auto_prompt=data.default_auto_prompt,
        default_auto_tag=data.default_auto_tag,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects(db: Session, skip: int = 0, limit: int = 50) -> list[Project]:
    statement = select(Project).order_by(Project.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(statement).all())


def count_projects(db: Session) -> int:
    statement = select(func.count()).select_from(Project)
    return int(db.scalar(statement) or 0)


def get_project(db: Session, project_id: UUID) -> Project | None:
    return db.get(Project, project_id)


def update_project(db: Session, project: Project, data: ProjectUpdate) -> Project:
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def get_project_stats(db: Session, project_id: UUID) -> dict:
    total_images = _count_images(db, project_id)
    favorite_images = _count_images(db, project_id, Image.favorite.is_(True))
    status_counts = {
        status: _count_images(db, project_id, Image.review_status == status)
        for status in ["pending", "analyzed", "adopted", "launched", "discarded"]
    }
    ocr_succeeded = _count_processing_status(db, project_id, OCRResult, "succeeded")
    ocr_failed = _count_processing_status(db, project_id, OCRResult, "failed")
    analysis_succeeded = _count_processing_status(db, project_id, AnalysisResult, "succeeded")
    analysis_failed = _count_processing_status(db, project_id, AnalysisResult, "failed")
    has_prompts = _count_distinct_related_images(db, project_id, PromptResult)
    tagged = _count_tagged_images(db, project_id)

    return {
        "total_images": total_images,
        "favorite_images": favorite_images,
        "status_counts": status_counts,
        "ocr_counts": {
            "succeeded": ocr_succeeded,
            "failed": ocr_failed,
            "missing": max(total_images - ocr_succeeded - ocr_failed, 0),
        },
        "analysis_counts": {
            "succeeded": analysis_succeeded,
            "failed": analysis_failed,
            "missing": max(total_images - analysis_succeeded - analysis_failed, 0),
        },
        "prompt_counts": {
            "has_prompts": has_prompts,
            "missing": max(total_images - has_prompts, 0),
        },
        "tag_counts": {
            "tagged": tagged,
            "untagged": max(total_images - tagged, 0),
        },
        "top_tags": _top_tags(db, project_id),
    }


def _count_images(db: Session, project_id: UUID, *filters) -> int:
    statement = select(func.count()).select_from(Image).where(Image.project_id == project_id, *filters)
    return int(db.scalar(statement) or 0)


def _count_processing_status(db: Session, project_id: UUID, model, status: str) -> int:
    statement = (
        select(func.count())
        .select_from(model)
        .join(Image, model.image_id == Image.id)
        .where(Image.project_id == project_id, model.status == status)
    )
    return int(db.scalar(statement) or 0)


def _count_distinct_related_images(db: Session, project_id: UUID, model) -> int:
    statement = (
        select(func.count(distinct(model.image_id)))
        .select_from(model)
        .join(Image, model.image_id == Image.id)
        .where(Image.project_id == project_id)
    )
    return int(db.scalar(statement) or 0)


def _count_tagged_images(db: Session, project_id: UUID) -> int:
    statement = (
        select(func.count(distinct(image_tags.c.image_id)))
        .select_from(image_tags)
        .join(Image, image_tags.c.image_id == Image.id)
        .where(Image.project_id == project_id)
    )
    return int(db.scalar(statement) or 0)


def _top_tags(db: Session, project_id: UUID) -> list[dict]:
    statement = (
        select(Tag.name, func.count(image_tags.c.image_id).label("count"))
        .select_from(image_tags)
        .join(Image, image_tags.c.image_id == Image.id)
        .join(Tag, image_tags.c.tag_id == Tag.id)
        .where(Image.project_id == project_id)
        .group_by(Tag.name)
        .order_by(func.count(image_tags.c.image_id).desc(), Tag.name.asc())
        .limit(10)
    )
    return [{"name": name, "count": int(count)} for name, count in db.execute(statement).all()]
