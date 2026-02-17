from app.infrastructure.db.db_models import UserDB
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.db.repositories.users.users_schemas import UserOut
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.cache.policy import CachePolicy
from app.application.services.users.projection_writer import UsersProjectionWriter
from app.core.errors.repo import NotFoundError
class GetUserUseCase:
    def __init__(
        self,
        *,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        cache: CachePolicy,
        writer: UsersProjectionWriter,
        ttl_item: int,
    ):
        self.repo = repo
        self.tc_users = tc_users
        self.cache = cache
        self.writer = writer
        self.ttl_item = ttl_item

    async def execute(self, user_id: str) -> UserOut:
        async def from_db() -> UserOut:
            row: UserDB | None = await self.repo.get(user_id)
            if not row or not row.raw:
                raise NotFoundError(f"User {user_id} not found in DB")
            return UserOut(**row.raw)

        async def refresh() -> UserOut:
            tc_user = await self.tc_users.get(user_id)
            await self.writer.upsert_one(tc_user)
            return UserOut(**tc_user)

        return await self.cache.cached_item(
            entity="users",
            entity_id=user_id,
            ttl=self.ttl_item,
            from_db=from_db,
            refresh=refresh,
        )
