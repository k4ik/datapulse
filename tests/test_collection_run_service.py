
from app.services.collection_run_service import (
    start_collection_run,
    complete_collection_run,
    fail_collection_run,
)


def test_start_collection_run(db_session):
    run = start_collection_run(db_session)

    assert run.id is not None
    assert run.status == "RUNNING"
    assert run.scraped == 0
    assert run.saved == 0
    assert run.skipped == 0
    assert run.started_at is not None
    assert run.finished_at is None


def test_complete_collection_run(db_session):
    run = start_collection_run(db_session)

    result = {
        "scraped": 1000,
        "saved": 800,
        "skipped": 200,
    }

    completed_run = complete_collection_run(
        db_session,
        run,
        result,
    )

    assert completed_run.status == "COMPLETED"
    assert completed_run.scraped == 1000
    assert completed_run.saved == 800
    assert completed_run.skipped == 200
    assert completed_run.finished_at is not None


def test_fail_collection_run(db_session):
    run = start_collection_run(db_session)

    error = RuntimeError("Scraping failed")

    failed_run = fail_collection_run(
        db_session,
        run,
        error,
    )

    assert failed_run.status == "FAILED"
    assert failed_run.error_message == "Scraping failed"
    assert failed_run.finished_at is not None
