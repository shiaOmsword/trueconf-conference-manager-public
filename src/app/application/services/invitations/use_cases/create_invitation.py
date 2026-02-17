from app.core.errors.service import ServiceError
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.db.db_models import ConferenceInvitationDB
from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationOut
from app.infrastructure.trueconf.gateways.invitations_gateway import TrueConfInvitationsGateway
from app.application.services.invitations.projection_writer import InvitationsProjectionWriter
from app.application.services.invitations.post_effects import InvitationsPostEffects
from dataclasses import dataclass, asdict
from app.application.services.users.users_service import UserService

@dataclass
class ObjectInvitation:
    id: str
    display_name: str
    
class CreateInvitationUseCase:
    def __init__(
        self, 
        *,
        repo: InvitationRepository,
        tc_invitations: TrueConfInvitationsGateway,
        cache: CachePolicy,
        writer: InvitationsProjectionWriter,
        effects: InvitationsPostEffects,
        user_svc: UserService,
    ):
        self.repo = repo
        self.tc_invitations = tc_invitations
        self.cache = cache
        self.writer = writer
        self.effects = effects
        self.user_svc = user_svc

    async def execute(self, conf_id:str, user_id:str) -> InvitationOut:
        try: 
            user = await self.user_svc.get_user(user_id) # 👈 await
            payload = ObjectInvitation(
                id=user.id,
                display_name=(user.display_name or user.login_name or user.id),
            )            
            
            tc_created = await self.tc_invitations.create(conf_id=conf_id,payload=asdict(payload))
            tc_created["conference_id"] = conf_id
            try:
                await self.writer.upsert_one(tc_created)
                await self.effects.invitation_changed(conf_id)
                
                return InvitationOut(**tc_created)
            except ServiceError:
                raise
                
        except Exception as tc_e:
            error_msg = f"Error while creating invite in TrueConf: {str(tc_e)}"
            raise ServiceError(code="422", message=error_msg)
        
        
