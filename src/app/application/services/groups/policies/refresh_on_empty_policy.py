from app.infrastructure.cache.freshness import FreshnessCache
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.application.services.groups.projection_writer import GroupsProjectionWriter
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter


class RefreshOnEmptyGroupsPolicy:
    def __init__(
        self,
        *,
        tc_groups: TrueConfGroupsGateway,
        writer: GroupsProjectionWriter,
        freshness: FreshnessCache,
        ttl_list: int,
    ):
        self.tc_groups = tc_groups
        self.writer = writer
        self.freshness = freshness
        self.ttl_list = ttl_list

    async def maybe_refresh(self, *, filter: GroupsTableFilter, result_total: int) -> bool:
        q = (filter.q or "").strip()
        if result_total != 0:
            return False

        # если пользователь ищет, но строка короткая — не дёргаем апстрим
        if q and len(q) < 3:
            return False

        list_key = self.freshness.key_list("groups")
        if await self.freshness.is_fresh(list_key):
            return False

        groups_tc = await self.tc_groups.list()
        await self.writer.upsert_many(groups_tc)
        await self.freshness.mark_fresh(list_key, self.ttl_list)
        return True
