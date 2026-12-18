from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.schemas.source import SourceCreate, SourceUpdate

def create_source(
    db: Session,
    source_data: SourceCreate,
    user_id: int,
) -> Source:
    data = source_data.model_dump(mode="json")
    data["source_metadata"] = data.pop("metadata")

    source = Source(
        **data,
        owner_id=user_id,
    )

    db.add(source)
    db.commit()
    db.refresh(source)

    return source


def get_sources(db: Session, user_id: int) -> list[Source]:
    sources = db.scalars(
        select(Source).where(
            Source.owner_id == user_id
        )
    ).all()

    return sources

def get_source(db: Session, source_id: int, user_id: int) -> Source | None:
    source = db.scalar(
        select(Source).where(
            Source.id == source_id,
            Source.owner_id == user_id
        )
    )

    if source is None:
        return None 

    return source


def update_source(
    db: Session,
    source_id: int,
    source_data: SourceUpdate,
    user_id: int,
) -> Source | None:
    source = db.scalar(
        select(Source).where(
            Source.id == source_id,
            Source.owner_id == user_id,
        )
    )

    if source is None:
        return None

    update_data = source_data.model_dump(
        mode="json",
        exclude_unset=True,
    )

    if "metadata" in update_data:
        update_data["source_metadata"] = update_data.pop("metadata")

    for key, value in update_data.items():
        setattr(source, key, value)

    db.commit()
    db.refresh(source)

    return source


def delete_source(
    db: Session,
    source_id: int,
    user_id: int,
) -> bool:
    source = db.scalar(
        select(Source).where(
            Source.id == source_id,
            Source.owner_id == user_id,
        )
    )

    if source is None:
        return False

    db.delete(source)
    db.commit()

    return True