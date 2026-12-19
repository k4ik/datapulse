
import pytest
from unittest.mock import AsyncMock

from app.routers import scraping as scraping_router
from app.services import scraping_service
from app.services.auth import register_user, authenticate_user


def create_auth_headers(db_session):
    register_user(
        db=db_session,
        email="scraper@example.com",
        password="StrongPassword123",
    )

    token = authenticate_user(
        db=db_session,
        email="scraper@example.com",
        password="StrongPassword123",
    )

    return {"Authorization": f"Bearer {token}"}


def test_scraping_api_creates_collection_run(
    client,
    db_session,
    monkeypatch,
):
    headers = create_auth_headers(db_session)

    books = [
        {
            "title": "Book One",
            "price": 10.99,
            "rating": "Three",
            "url": "https://books.toscrape.com/book-one",
        },
        {
            "title": "Book Two",
            "price": 15.99,
            "rating": "Four",
            "url": "https://books.toscrape.com/book-two",
        },
    ]

    mock_scraper = AsyncMock(return_value=books)

    monkeypatch.setattr(
        scraping_service,
        "scrape_all_books",
        mock_scraper,
    )

    response = client.post(
        "/scraping/books",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["scraped"] == 2
    assert data["saved"] == 2
    assert data["skipped"] == 0
    assert data["status"] == "COMPLETED"
    assert data["run_id"] is not None

    mock_scraper.assert_awaited_once_with(
        scraping_service.BOOKS_URL
    )

    history_response = client.get(
        "/scraping/runs",
        headers=headers,
    )

    assert history_response.status_code == 200

    history = history_response.json()

    assert len(history) == 1
    assert history[0]["id"] == data["run_id"]
    assert history[0]["status"] == "COMPLETED"
    assert history[0]["scraped"] == 2
    assert history[0]["saved"] == 2

def test_scraping_api_requires_authentication(client, monkeypatch):
    mock_scraper = AsyncMock()

    monkeypatch.setattr(
        scraping_service,
        "scrape_all_books",
        mock_scraper,
    )

    response = client.post("/scraping/books")

    assert response.status_code == 401
    mock_scraper.assert_not_awaited()