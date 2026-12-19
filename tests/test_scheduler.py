
import pytest
from unittest.mock import AsyncMock

from app.core import scheduler as scheduler_module


@pytest.mark.asyncio
async def test_collect_books_success(db_session, monkeypatch):
    monkeypatch.setattr(
        scheduler_module,
        "SessionLocal",
        lambda: db_session,
    )

    mock_scrape = AsyncMock(return_value={
        "run_id": 1,
        "status": "COMPLETED",
        "scraped": 1000,
        "saved": 800,
        "skipped": 200,
    })

    monkeypatch.setattr(
        scheduler_module,
        "scrape_and_save_books",
        mock_scrape,
    )

    await scheduler_module.collect_books()

    mock_scrape.assert_awaited_once_with(db_session)


@pytest.mark.asyncio
async def test_collect_books_failure(db_session, monkeypatch):
    monkeypatch.setattr(
        scheduler_module,
        "SessionLocal",
        lambda: db_session,
    )

    mock_scrape = AsyncMock(
        side_effect=RuntimeError("Scraping failed")
    )

    monkeypatch.setattr(
        scheduler_module,
        "scrape_and_save_books",
        mock_scrape,
    )

    await scheduler_module.collect_books()

    mock_scrape.assert_awaited_once_with(db_session)
