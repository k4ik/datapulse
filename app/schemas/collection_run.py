
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CollectionRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    scraped: int
    saved: int
    skipped: int
    error_message: str | None
    started_at: datetime
    finished_at: datetime | None
