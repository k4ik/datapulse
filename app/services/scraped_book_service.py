from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.scraped_book import ScrapedBook

def save_scraped_books(db: Session, records: list[dict]) -> dict:
    if not records:
        return {"saved": 0, "skipped": 0}

    urls = [record["url"] for record in records]

    existing_urls = set(
        db.scalars(
            select(ScrapedBook.url).where(
                ScrapedBook.url.in_(urls)
            )
        ).all()
    )

    new_books = []
    seen_urls = set(existing_urls)

    for record in records:
        url = record["url"]

        if url in seen_urls:
            continue

        new_books.append(ScrapedBook(**record))
        seen_urls.add(url)

    db.add_all(new_books)
    db.commit()

    return {
        "saved": len(new_books),
        "skipped": len(records) - len(new_books),
    }

