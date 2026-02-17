from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository

class GroupsProjectionWriter:
    def __init__(self, uow: UnitOfWork, repo: GroupRepository):
        self.uow = uow
        self.repo = repo

    async def upsert_one(self, tc_group: dict) -> None:
        async with self.uow:
            await self.repo.upsert_from_trueconf(self.repo.tc_mapper, tc_group)
            await self.uow.commit()

    async def upsert_many(self, tc_group: list[dict]) -> None:
        async with self.uow:
            await self.repo.upsert_many_from_trueconf(self.repo.tc_mapper, tc_group)
            await self.uow.commit()
    
    async def delete_one(self, group_id: str) -> None:
        async with self.uow:
            obj = await self.repo.get(group_id)
            if obj:
                await self.repo.delete(obj)   # hard-delete
            await self.uow.commit()
