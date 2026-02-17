from app.core.errors.service import ServiceError
from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter
from app.application.services.invitations.post_effects import InvitationsPostEffects

from app.core.config import settings
class DeleteInvitationUseCase:
    def __init__(
        self, 
        *,
        repo: InvitationRepository,
        tc_invitations: TrueConfInvitationsGateway,
        writer: InvitationsProjectionWriter,
        effects: InvitationsPostEffects,
    ):
        self.repo = repo
        self.tc_invitations = tc_invitations
        self.writer = writer
        self.effects = effects

    async def execute(self, conf_id: str, *, tc_user_id: str) -> dict:
        if tc_user_id in settings.trueconf_admins_id:
            raise ServiceError("400","Impossible to delete",400, ("It is admin", False)) 
        tc_deleted = await self.tc_invitations.delete(conf_id=conf_id, inv_id=tc_user_id)
        await self.writer.delete_one(tc_user_id)  # 👈
        await self.effects.invitation_deleted(conf_id)
        return tc_deleted
        
        
