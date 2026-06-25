from datetime import datetime
from pydantic import BaseModel


class HistoryItem(BaseModel):
    id: int
    url: str
    title: str
    created_at: datetime
    endpoints_count: int

    class Config:
        from_attributes = True
