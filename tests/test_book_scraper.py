from bs4 import BeautifulSoup
from app.scrapers.book_scraper import extract_books
from app.scrapers.book_scraper import get_next_page
import httpx
import pytest
from app.scrapers.book_scraper import scrape_all_books
from app.scrapers.book_scraper import fetch_page
from app.core import retry as retry_module

def test_extract_books():
    html = """
    <html>
        <body>
            <article class="product_pod">
                <h3>
                    <a href="book-one.html" title="Book One">Book One</a>
                </h3>
                <p class="price_color">£20.00</p>
                <p class="star-rating Three"></p>
            </article>
        </body>
    </html>
    """

    soup = BeautifulSoup(html, "html.parser")

    result = extract_books(
        soup,
        "https://books.toscrape.com/catalogue/page-1.html",
    )

    assert len(result) == 1
    assert result[0]["title"] == "Book One"
    assert result[0]["price"] == "£20.00"
    assert result[0]["rating"] == "Three"
    assert result[0]["url"] == (
        "https://books.toscrape.com/catalogue/book-one.html"
    )

def test_extract_books_skips_invalid_books():
    html = """
    <article class="product_pod">
        <h3><a href="book.html" title="Book"></a></h3>
    </article>
    """

    soup = BeautifulSoup(html, "html.parser")

    result = extract_books(
        soup,
        "https://books.toscrape.com/catalogue/",
    )

    assert result == []




def test_get_next_page():
    html = """
    <ul class="pager">
        <li class="next">
            <a href="page-2.html">next</a>
        </li>
    </ul>
    """

    soup = BeautifulSoup(html, "html.parser")

    result = get_next_page(
        soup,
        "https://books.toscrape.com/catalogue/page-1.html",
    )

    assert result == (
        "https://books.toscrape.com/catalogue/page-2.html"
    )


def test_get_next_page_returns_none():
    soup = BeautifulSoup("<html></html>", "html.parser")

    result = get_next_page(
        soup,
        "https://books.toscrape.com/",
    )

    assert result is None

@pytest.mark.asyncio
async def test_fetch_page():
    html = """
    <html>
        <h1>Test Page</h1>
    </html>
    """

    def mock_handler(request):
        return httpx.Response(
            200,
            text=html,
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await fetch_page(
            client,
            "https://example.com",
        )

    assert result.title is None
    assert result.h1.get_text() == "Test Page"

@pytest.mark.asyncio
async def test_fetch_page_http_error():
    url = "https://example.com"

    def mock_handler(request):
        return httpx.Response(
            404,
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.HTTPStatusError):
            await fetch_page(client, url)

@pytest.mark.asyncio
async def test_scrape_all_books(monkeypatch):
    from app.scrapers import book_scraper

    pages = {
        "https://example.com/": """
            <article class="product_pod">
                <h3><a href="book1.html" title="Book One">Book One</a></h3>
                <p class="price_color">£20.00</p>
                <p class="star-rating Three"></p>
            </article>
            <li class="next"><a href="page2.html">next</a></li>
        """,
        "https://example.com/page2.html": """
            <article class="product_pod">
                <h3><a href="book2.html" title="Book Two">Book Two</a></h3>
                <p class="price_color">£30.00</p>
                <p class="star-rating Five"></p>
            </article>
        """,
    }

    async def mock_fetch_page(client, url):
        return BeautifulSoup(pages[url], "html.parser")

    async def mock_sleep(seconds):
        pass

    monkeypatch.setattr(book_scraper, "fetch_page", mock_fetch_page)
    monkeypatch.setattr(book_scraper.asyncio, "sleep", mock_sleep)

    result = await scrape_all_books("https://example.com/")

    assert len(result) == 2
    assert result[0]["title"] == "Book One"
    assert result[1]["title"] == "Book Two"
    assert result[1]["url"] == "https://example.com/book2.html"


@pytest.mark.asyncio
async def test_fetch_page_timeout(monkeypatch):
    url = "https://example.com"

    def mock_handler(request):
        raise httpx.TimeoutException(
            "Connection timed out",
            request=request,
        )

    async def fake_sleep(delay):
        pass

    monkeypatch.setattr(
        retry_module.asyncio,
        "sleep",
        fake_sleep,
    )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        with pytest.raises(httpx.TimeoutException):
            await fetch_page(client, url)