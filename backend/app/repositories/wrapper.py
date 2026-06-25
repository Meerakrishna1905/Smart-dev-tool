from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.database import GeneratedWrapper
from app.repositories.base import BaseRepository


class GeneratedWrapperRepository(BaseRepository[GeneratedWrapper]):
    def __init__(self):
        super().__init__(GeneratedWrapper)

    async def get_by_api_id_and_lang(
        self, db: AsyncSession, api_id: int, language: str
    ) -> Optional[GeneratedWrapper]:
        result = await db.execute(
            select(self.model).filter(
                self.model.api_id == api_id,
                self.model.language == language.lower()
            )
        )
        return result.scalars().first()

    async def get_by_api_id(self, db: AsyncSession, api_id: int) -> List[GeneratedWrapper]:
        result = await db.execute(
            select(self.model).filter(self.model.api_id == api_id)
        )
        return list(result.scalars().all())


wrapper_repo = GeneratedWrapperRepository()
