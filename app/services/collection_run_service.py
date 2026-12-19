
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.collection_run import CollectionRun


def start_collection_run(db: Session) -> CollectionRun:
    run = CollectionRun(status="RUNNING")

    db.add(run)
    db.commit()
    db.refresh(run)

    return run


def complete_collection_run(
    db: Session,
    run: CollectionRun,
    result: dict,
) -> CollectionRun:
    run.status = "COMPLETED"
    run.scraped = result["scraped"]
    run.saved = result["saved"]
    run.skipped = result["skipped"]
    run.finished_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(run)

    return run


def fail_collection_run(
    db: Session,
    run: CollectionRun,
    error: Exception,
) -> CollectionRun:
    run.status = "FAILED"
    run.error_message = str(error)
    run.finished_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(run)

    return run
