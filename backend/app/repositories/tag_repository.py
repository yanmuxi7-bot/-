from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Image, Tag
from app.schemas.tag import TagCreate


def normalize_tag_name(name: str) -> str:
    return name.strip()


def create_tag(db: Session, data: TagCreate) -> Tag:
    tag = Tag(
        name=normalize_tag_name(data.name),
        category=data.category.strip() if data.category else None,
        color=data.color.strip() if data.color else None,
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def get_tag(db: Session, tag_id: UUID) -> Tag | None:
    return db.get(Tag, tag_id)


def get_tag_by_name(db: Session, name: str) -> Tag | None:
    normalized_name = normalize_tag_name(name)
    statement = select(Tag).where(Tag.name == normalized_name)
    return db.scalars(statement).one_or_none()


def get_or_create_tag(db: Session, data: TagCreate) -> Tag:
    tag = get_tag_by_name(db, data.name)
    if tag is not None:
        return tag
    return create_tag(db, data)


def list_tags(db: Session, skip: int = 0, limit: int = 100) -> list[Tag]:
    statement = select(Tag).order_by(Tag.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(statement).all())


def count_tags(db: Session) -> int:
    statement = select(func.count()).select_from(Tag)
    return int(db.scalar(statement) or 0)


def list_tags_by_image_id(db: Session, image_id: UUID) -> list[Tag]:
    image = db.get(Image, image_id)
    if image is None:
        return []
    return sorted(image.tags, key=lambda tag: tag.created_at)


def bind_tag_to_image(db: Session, image: Image, tag: Tag) -> Tag:
    if tag not in image.tags:
        image.tags.append(tag)
        db.commit()
        db.refresh(image)
    return tag


def unbind_tag_from_image(db: Session, image: Image, tag: Tag) -> None:
    if tag in image.tags:
        image.tags.remove(tag)
        db.commit()
