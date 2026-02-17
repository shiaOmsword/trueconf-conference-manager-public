from app.core.errors.repo import NotFoundError
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.db.db_models import ConferenceInvitationDB
from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationOut
from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter

class GetInvitationUseCase:
    def __init__(
        self, 
        *,
        repo: InvitationRepository,
        tc_invitations: TrueConfInvitationsGateway,
        cache: CachePolicy,
        writer: InvitationsProjectionWriter,
        ttl_item: int,
    ):
        self.repo = repo
        self.tc_invitations = tc_invitations
        self.cache = cache
        self.writer = writer
        self.ttl_item = ttl_item

    async def execute(self, conf_id:str, invite_id: str) -> InvitationOut:
        async def from_db() -> InvitationOut:
            row: ConferenceInvitationDB | None = await self.repo.get(invite_id)
            if not row or not row.raw:
                raise NotFoundError(f"Invitation {invite_id}  of conference {conf_id} not found in DB")
            return InvitationOut(**row.raw)            
        
        async def refresh() -> InvitationOut:
            tc_invitation = await self.tc_invitations.get(conf_id=conf_id, inv_id=invite_id)
            await self.writer.upsert_one(tc_invitation)
            return InvitationOut(**tc_invitation)
        
        return await self.cache.cached_item(
            entity="invitations",
            entity_id=invite_id,
            ttl=self.ttl_item,
            from_db=from_db,
            refresh=refresh
        )