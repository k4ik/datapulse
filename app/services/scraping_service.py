
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.scrapers.book_scraper import scrape_all_books
from app.services.scraped_book_service import save_scraped_books
from app.services.collection_run_service import (
    start_collection_run,
    complete_collection_run,
    fail_collection_run,
)

BOOKS_URL = "https://books.toscrape.com/"


async def scrape_and_save_books(db: Session) -> dict:
    run = start_collection_run(db)

    try:
        books = await scrape_all_books(BOOKS_URL)
        result = save_scraped_books(db, books)

        collection_result = {
            "scraped": len(books),
            **result,
        }

        complete_collection_run(db, run, collection_result)

        return {
            **collection_result,
            "run_id": run.id,
            "status": "COMPLETED",
        }

    except Exception as error:
        db.rollback()
        fail_collection_run(db, run, error)
        raise
