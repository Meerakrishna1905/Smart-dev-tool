from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.models.database import APIDocumentation
from app.repositories.base import BaseRepository


class APIDocumentationRepository(BaseRepository[APIDocumentation]):
    def __init__(self):
        super().__init__(APIDocumentation)

    async def get_by_url(self, db: AsyncSession, url: str) -> Optional[APIDocumentation]:
        result = await db.execute(select(self.model).filter(self.model.url == url))
        return result.scalars().first()

    async def get_history(self, db: AsyncSession) -> List[APIDocumentation]:
        result = await db.execute(
            select(self.model)
            .options(selectinload(self.model.endpoints))
            .order_by(self.model.created_at.desc())
        )
        return list(result.scalars().all())


api_doc_repo = APIDocumentationRepository()

