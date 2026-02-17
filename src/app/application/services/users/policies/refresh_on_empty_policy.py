from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.application.services.users.projection_writer import UsersProjectionWriter
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter

class RefreshOnEmptyUsersPolicy:
    def __init__(
        self,
        *,
        tc_users: TrueConfUsersGateway,
        writer: UsersProjectionWriter,
        freshness: FreshnessCache,
        ttl_list: int,
    ):
        self.tc_users = tc_users
        self.writer = writer
        self.freshness = freshness
        self.ttl_list = ttl_list

    async def maybe_refresh(self, *, filter: UsersTableFilter, result_total: int) -> bool:
        q = (filter.q or "").strip()
        if result_total != 0:
            return False

        # если пользователь ищет, но строка короткая — не дёргаем апстрим
        if q and len(q) < 3:
            return False

        list_key = self.freshness.key_list("users")
        if await self.freshness.is_fresh(list_key):
            return False

        users_tc = await self.tc_users.list()
        await self.writer.upsert_many(users_tc)
        await self.freshness.mark_fresh(list_key, self.ttl_list)

        return True
