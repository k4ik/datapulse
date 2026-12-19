import pytest
from app.core.scheduler import scheduler, register_jobs


def test_register_jobs():
    register_jobs()

    job = scheduler.get_job("daily_book_collection")

    assert job is not None
    assert job.name == "Daily Book Collection"
    assert job.trigger.interval.total_seconds() == 86400

    scheduler.remove_job("daily_book_collection")