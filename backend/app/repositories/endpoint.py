from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.database import Endpoint
from app.repositories.base import BaseRepository


class EndpointRepository(BaseRepository[Endpoint]):
    def __init__(self):
        super().__init__(Endpoint)

    async def get_by_api_id(self, db: AsyncSession, api_id: int) -> List[Endpoint]:
        result = await db.execute(select(self.model).filter(self.model.api_id == api_id))
        return list(result.scalars().all())


endpoint_repo = EndpointRepository()
