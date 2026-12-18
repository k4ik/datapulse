from sqlalchemy.orm import Session

from app.scrapers.book_scraper import scrape_all_books
from app.services.scraped_book_service import save_scraped_books

BOOKS_URL = "https://books.toscrape.com/"


async def scrape_and_save_books(db: Session) -> dict:
    books = await scrape_all_books(BOOKS_URL)

    result = save_scraped_books(db, books)

    return {
        "scraped": len(books),
        **result,
    }