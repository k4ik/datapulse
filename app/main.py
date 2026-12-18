from fastapi import FastAPI
from app.routers import health, records, sources, auth, scraping
from app.routers.auth import router as auth_router
from app.core.dependencies import get_current_user

from app.database.base import Base
from app.database.session import engine
from app.models import Source

app = FastAPI(
    title="DataPulse API",
    description="Public Data Collection & Processing Platform",
    version="1.0.0",
)

app.include_router(health.router)
app.include_router(records.router)
app.include_router(sources.router)
app.include_router(auth_router)
app.include_router(scraping.router)

Base.metadata.create_all(bind=engine)

@app.get("/")
async def root():
    return {
        "message": "Welcome to DataPulse API",
        "version": app.version,
    }


@app.get("/about")
async def about():
    return {
        "name": "DataPulse",
        "description": "A public data collection and processing platform.",
        "purpose": "Collect, validate, process, and organize data from external APIs and public sources.",
        "features": [
            "External API integration",
            "Data validation and normalization",
            "Data storage and retrieval",
            "CSV and Excel report generation",
            "Automated data collection",
        ],
    }


@app.get("/version")
async def get_version():
    return {
        "version": app.version
    }
