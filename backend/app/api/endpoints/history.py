import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db
from app.schemas.history import HistoryItem
from app.repositories.api_doc import api_doc_repo

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", response_model=List[HistoryItem])
async def get_history(db: AsyncSession = Depends(get_db)):
    """
    Retrieves previous documentation analysis history.
    """
    try:
        docs = await api_doc_repo.get_history(db)
        history_items = []
        for doc in docs:
            history_items.append(
                HistoryItem(
                    id=doc.id,
                    url=doc.url,
                    title=doc.title or "API Documentation",
                    created_at=doc.created_at,
                    endpoints_count=len(doc.endpoints)
                )
            )
        return history_items
    except Exception as e:
        logger.error(f"Error retrieving history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while retrieving history."
        )
