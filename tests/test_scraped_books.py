def test_save_scraped_books(db_session):
    from app.services.scraped_book_service import save_scraped_books

    records = [
        {
            "title": "A Light in the Attic",
            "price": "£51.77",
            "rating": "Three",
            "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
        },
        {
            "title": "Tipping the Velvet",
            "price": "£53.74",
            "rating": "One",
            "url": "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html",
        },
    ]

    result = save_scraped_books(db_session, records)

    assert result == {"saved": 2, "skipped": 0}


def test_save_scraped_books_skips_duplicates(db_session):
    from app.services.scraped_book_service import save_scraped_books

    existing = {
        "title": "A Light in the Attic",
        "price": "£51.77",
        "rating": "Three",
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    }

    new = {
        "title": "Tipping the Velvet",
        "price": "£53.74",
        "rating": "One",
        "url": "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html",
    }

    save_scraped_books(db_session, [existing])

    result = save_scraped_books(db_session, [existing, new])

    assert result == {"saved": 1, "skipped": 1}