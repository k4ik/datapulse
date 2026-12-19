
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.logger import logger
from app.database.session import SessionLocal
from app.services.scraping_service import scrape_and_save_books

scheduler = AsyncIOScheduler(
    job_defaults={
        "max_instances": 1,
        "coalesce": True,
        "misfire_grace_time": 300,
    }
)


async def collect_books():
    db = SessionLocal()

    try:
        result = await scrape_and_save_books(db)

        logger.info(
            "Automated collection completed. Run ID: %s | Scraped: %s | Saved: %s | Skipped: %s",
            result["run_id"],
            result["scraped"],
            result["saved"],
            result["skipped"],
        )

    except Exception:
        logger.exception("Automated book collection failed.")

    finally:
        db.close()


def register_jobs():
    scheduler.add_job(
        collect_books,
        trigger="interval",
        hours=24,
        id="daily_book_collection",
        name="Daily Book Collection",
        replace_existing=True,
    )
