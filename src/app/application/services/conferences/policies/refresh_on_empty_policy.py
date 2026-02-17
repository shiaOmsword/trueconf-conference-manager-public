from app.infrastructure.cache.freshness import FreshnessCache

from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter
from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter

class RefreshOnEmptyConferencesPolicy:
    def __init__(
        self,
        *,
        tc_conferences: TrueConfConferencesGateway,
        writer: ConferencesProjectionWriter,
        freshness: FreshnessCache,
        ttl_list: int,
    ):
        self.tc_conferences = tc_conferences
        self.writer = writer
        self.freshness =freshness
        self.ttl_list = ttl_list
        
    # если пустая бд, то делаем запрос, кэшируем и вставляем в бд
    async def maybe_refresh( 
        self,
        *,
        filter: ConferencesTableFilter,
        result_total: int,
    ) -> bool:
        q = (filter.q or "").strip()
        
        if result_total != 0:
            return False

        # если пользователь ищет, но строка короткая — не дёргаем апстрим
        if q and len(q) < 3:
            return False
        
        list_key = self.freshness.key_list("conferences")
        if await self.freshness.is_fresh(list_key):
            return False
        
        conferences_tc = await self.tc_conferences.list()
        
        await self.writer.upsert_many(conferences_tc)
        await self.freshness.mark_fresh(list_key, self.ttl_list)
        return True
        
        