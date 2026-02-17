from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository

class ConferencesProjectionWriter:
    def __init__(self, uow: UnitOfWork, repo: ConferenceRepository) -> None:
        self.uow = uow
        self.repo = repo
        
    async def upsert_one( self, tc_conference:dict) -> None:
        async with self.uow:
            await self.repo.upsert_from_trueconf(self.repo.tc_mapper, tc_conference)
            await self.uow.commit()
    
    async def upsert_many(self, tc_conference: list[dict]) -> None:
        async with self.uow:
            await self.repo.upsert_many_from_trueconf(self.repo.tc_mapper, tc_conference)
            await self.uow.commit()
            
    async def delete_one(self, conference_id: str) -> None:
        async with self.uow:
            obj = await self.repo.get(conference_id)
            if obj:
                await self.repo.delete(obj)
            await self.uow.commit()