import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import asyncio

async def fetch_page(
    client: httpx.AsyncClient,
    url: str,
) -> BeautifulSoup:
    try:
        response = await client.get(url)
        response.raise_for_status()

    except httpx.TimeoutException as error:
        raise RuntimeError(f"Request timed out: {url}") from error

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"HTTP error {error.response.status_code}: {url}"
        ) from error

    except httpx.RequestError as error:
        raise RuntimeError(f"Request failed: {error}") from error

    return BeautifulSoup(response.text, "html.parser")


def extract_books(soup: BeautifulSoup, current_url: str) -> list[dict]:
    books = []

    for book in soup.select("article.product_pod"):
        title_element = book.select_one("h3 a")
        price_element = book.select_one(".price_color")
        rating_element = book.select_one(".star-rating")

        if not all([title_element, price_element, rating_element]):
            continue

        books.append({
            "title": title_element.get("title"),
            "price": price_element.get_text(strip=True),
            "rating": rating_element.get("class")[1],
            "url": urljoin(current_url, title_element.get("href")), 
        })

    return books

def get_next_page(soup: BeautifulSoup, current_url: str) -> str | None:
    next_link = soup.select_one("li.next a")

    if not next_link:
        return None

    return urljoin(current_url, next_link.get("href"))

async def scrape_all_books(start_url: str) -> list[dict]:
    all_books = []
    current_url = start_url

    async with httpx.AsyncClient(
        timeout=10.0,
        headers={"User-Agent": "DataPulse/1.0"},
    ) as client:

        while current_url:
            soup = await fetch_page(client, current_url)

            all_books.extend(extract_books(soup, current_url))

            current_url = get_next_page(soup, current_url)

            if current_url:
                await asyncio.sleep(1)

    return all_books