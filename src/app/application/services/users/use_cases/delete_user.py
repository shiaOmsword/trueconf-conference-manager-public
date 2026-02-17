
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.application.services.users.post_effects import UsersPostEffects

class DeleteUserUseCase:
    def __init__(
        self,
        uow: UnitOfWork,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        effects: UsersPostEffects,
):
        self.uow = uow
        self.repo = repo
        self.tc_users = tc_users
        self.effects = effects
    
    async def execute(self, user_id: str) -> dict:
        res = await self.tc_users.delete(user_id)

        async with self.uow:
            obj = await self.repo.get(user_id)
            if obj:
                await self.repo.delete(obj)
            await self.uow.commit()

        await self.effects.user_deleted(user_id)

        return res
        