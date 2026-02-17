from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.db.repositories.users.users_schemas import UserOut
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.cache.policy import CachePolicy
from app.application.services.users.projection_writer import UsersProjectionWriter

class ListUsersUseCase:
    def __init__(
        self,
        *,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        cache: CachePolicy,
        writer: UsersProjectionWriter,
        ttl_list: int,
    ):
        self.repo = repo
        self.tc_users = tc_users
        self.cache = cache
        self.writer = writer
        self.ttl_list = ttl_list

    async def execute(self) -> list[UserOut]:
        async def from_db() -> list[UserOut]:
            page = await self.repo.list_page(limit=50000, offset=0)
            return [UserOut(**u.raw) for u in page.items if u.raw]

        async def refresh() -> list[UserOut]:
            users_tc = await self.tc_users.list()
            await self.writer.upsert_many(users_tc)
            # возвращаем то, что пришло из TC (быстрее/проще), или можно перечитать из DB — как решишь
            return [UserOut(**u) for u in users_tc]

        return await self.cache.cached_list(
            entity="users",
            ttl=self.ttl_list,
            from_db=from_db,
            refresh=refresh,
        )
