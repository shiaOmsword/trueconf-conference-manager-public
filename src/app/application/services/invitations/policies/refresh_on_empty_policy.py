from app.infrastructure.cache.freshness import FreshnessCache

from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter

class RefreshOnEmptyInvitationsPolicy:
    def __init__(
        self,
        *,
        tc_invitations: TrueConfInvitationsGateway,
        writer: InvitationsProjectionWriter,
        freshness: FreshnessCache,
        ttl_list: int,
    ):
        self.tc_invitations = tc_invitations
        self.writer = writer
        self.freshness =freshness
        self.ttl_list = ttl_list    
        
    async def maybe_refresh( 
        self,
        *,
        filter: InvitationsTableFilter,
        result_total: int,
        conf_id: str, 
    ) -> bool:
        q = (filter.q or "").strip()
        
        if result_total != 0:
            return False

        # если пользователь ищет, но строка короткая — не дёргаем апстрим
        if q and len(q) < 3:
            return False
        
        list_key = self.freshness.key_list("invitations")
        if await self.freshness.is_fresh(list_key):
            return False
        
        invitations_tc = await self.tc_invitations.list(conf_id)
        
        await self.writer.upsert_many(invitations_tc)
        await self.freshness.mark_fresh(list_key, self.ttl_list)
        return True        