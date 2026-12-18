from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.scraping_service import scrape_and_save_books

router = APIRouter(
    prefix="/scraping",
    tags=["Scraping"],
)


@router.post("/books")
async def scrape_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await scrape_and_save_books(db)