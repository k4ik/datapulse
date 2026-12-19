
import pytest
from unittest.mock import AsyncMock, Mock

from app.services import scraping_service


@pytest.mark.asyncio
async def test_scrape_and_save_books_success(db_session, monkeypatch):
    books = [
        {"title": "Book One"},
        {"title": "Book Two"},
    ]

    mock_scrape = AsyncMock(return_value=books)
    mock_save = Mock(return_value={"saved": 2, "skipped": 0})

    monkeypatch.setattr(scraping_service, "scrape_all_books", mock_scrape)
    monkeypatch.setattr(scraping_service, "save_scraped_books", mock_save)

    result = await scraping_service.scrape_and_save_books(db_session)

    mock_scrape.assert_awaited_once_with(scraping_service.BOOKS_URL)
    mock_save.assert_called_once_with(db_session, books)

    assert result["scraped"] == 2
    assert result["saved"] == 2
    assert result["skipped"] == 0
    assert result["status"] == "COMPLETED"
    assert result["run_id"] is not None


@pytest.mark.asyncio
async def test_scrape_and_save_books_scraping_failure(db_session, monkeypatch):
    mock_scrape = AsyncMock(side_effect=RuntimeError("Scraping failed"))
    mock_save = Mock()

    monkeypatch.setattr(scraping_service, "scrape_all_books", mock_scrape)
    monkeypatch.setattr(scraping_service, "save_scraped_books", mock_save)

    with pytest.raises(RuntimeError, match="Scraping failed"):
        await scraping_service.scrape_and_save_books(db_session)

    mock_save.assert_not_called()

    from app.models.collection_run import CollectionRun

    run = db_session.query(CollectionRun).one()

    assert run.status == "FAILED"
    assert run.error_message == "Scraping failed"
    assert run.finished_at is not None


@pytest.mark.asyncio
async def test_scrape_and_save_books_persistence_failure(db_session, monkeypatch):
    books = [{"title": "Book One"}]

    mock_scrape = AsyncMock(return_value=books)
    mock_save = Mock(side_effect=RuntimeError("Database write failed"))

    monkeypatch.setattr(scraping_service, "scrape_all_books", mock_scrape)
    monkeypatch.setattr(scraping_service, "save_scraped_books", mock_save)

    with pytest.raises(RuntimeError, match="Database write failed"):
        await scraping_service.scrape_and_save_books(db_session)

    from app.models.collection_run import CollectionRun

    run = db_session.query(CollectionRun).one()

    assert run.status == "FAILED"
    assert run.error_message == "Database write failed"
    assert run.finished_at is not None
