from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository

class InvitationsProjectionWriter:
    def __init__(self, uow: UnitOfWork, repo: InvitationRepository):
        self.uow = uow
        self.repo = repo    
    
    async def upsert_one(self, tc_invite: dict) -> None:
        async with self.uow:
            await self.repo.upsert_from_trueconf(self.repo.tc_mapper, tc_invite)
            await self.uow.commit()

    async def upsert_many(self, tc_invite: list[dict]) -> None:
        async with self.uow:
            await self.repo.upsert_many_from_trueconf(self.repo.tc_mapper, tc_invite)
            await self.uow.commit()
    
    async def delete_one(self, tc_invite: str) -> None:
        async with self.uow:
            if not isinstance(tc_invite, str):
                obj = await self.repo.get(tc_invite)
            else:
                obj = await self.delete_one_by_user_id(tc_invite)
            if obj:
                await self.repo.delete(obj)   # hard-delete
            await self.uow.commit()
    
    async def delete_one_by_user_id(self, user_id:str):
        obj = await self.repo.get_by_user_id(user_id)
        return obj
