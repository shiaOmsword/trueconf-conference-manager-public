from app.core.errors.repo import NotFoundError
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationOut
from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter

class ListInvitationUseCase:
    def __init__(
        self, 
        *,
        repo: InvitationRepository,
        tc_invitations: TrueConfInvitationsGateway,
        cache: CachePolicy,
        writer: InvitationsProjectionWriter,
        ttl_list: int,
    ):
        self.repo = repo
        self.tc_invitations = tc_invitations
        self.cache = cache
        self.writer = writer
        self.ttl_list = ttl_list

    async def execute(self, conf_id:str) -> list[InvitationOut]:
        async def from_db() -> list[InvitationOut]:
            page = await self.repo.list_page()
            return [InvitationOut(**r.raw) for r in page.items]       
        
        async def refresh() -> InvitationOut:
            invitations = await self.tc_invitations.list(conf_id=conf_id)
            await self.writer.upsert_many(invitations)
            return [InvitationOut(**i)  for i in invitations]
        
        return await self.cache.cached_list(
            entity="invitations",
            ttl=1,
            from_db=from_db,
            refresh=refresh
        )