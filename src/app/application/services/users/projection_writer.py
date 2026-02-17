from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.users.users_repo import UserRepository

class UsersProjectionWriter:
    def __init__(self, uow: UnitOfWork, repo: UserRepository):
        self.uow = uow
        self.repo = repo

    async def upsert_one(self, tc_user: dict) -> None:
        async with self.uow:
            await self.repo.upsert_from_trueconf(self.repo.tc_mapper, tc_user)
            await self.uow.commit()

    async def upsert_many(self, tc_users: list[dict]) -> None:
        async with self.uow:
            await self.repo.upsert_many_from_trueconf(self.repo.tc_mapper, tc_users)
            await self.uow.commit()
