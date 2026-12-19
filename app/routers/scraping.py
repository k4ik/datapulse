from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.scraping_service import scrape_and_save_books
from sqlalchemy import desc
from app.models.collection_run import CollectionRun
from app.schemas.collection_run import CollectionRunResponse
from sqlalchemy.orm import Session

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

@router.get("/runs", response_model=list[CollectionRunResponse])
def get_collection_runs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(CollectionRun)
        .order_by(desc(CollectionRun.started_at))
        .offset(offset)
        .limit(limit)
        .all()
    )
