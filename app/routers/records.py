from fastapi import APIRouter

router = APIRouter(
    prefix="/records",
    tags=["Records"],
)


@router.get("/search")
async def search_records(
    q: str,
    limit: int = 10,
):
    return {
        "query": q,
        "limit": limit,
        "records": [],
    }


@router.get("/")
async def get_records(
    source_id: int | None = None,
):
    return {
        "source_id": source_id,
        "records": [],
    }


@router.get("/{record_id}")
async def get_record(record_id: int):
    return {
        "id": record_id,
        "title": "Example record",
        "source_id": 1,
    }
