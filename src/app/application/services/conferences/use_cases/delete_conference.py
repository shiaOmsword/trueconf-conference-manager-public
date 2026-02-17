from app.core.errors.service import ServiceError
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter
from app.application.services.conferences.post_effects import ConferencesPostEffects

from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository


class DeleteConferenceUseCase:
    def __init__(
        self,
        repo: ConferenceRepository,
        writer: ConferencesProjectionWriter,
        tc_confs: TrueConfConferencesGateway,
        effects: ConferencesPostEffects,
    ):
        self.repo = repo
        self.writer = writer
        self.tc_confs = tc_confs
        self.effects = effects
    
    async def execute(self, c_id:str)-> dict:
        try:
            res = await self.tc_confs.delete(c_id)

            try:
                await self.writer.delete_one(c_id)
            except:
                pass
            
            await self.effects.conference_deleted(c_id)
                
            return res
        
        except Exception as e:
            error_msg = f"Error while deleting conference in {str(e)}"
            raise ServiceError(code="422", message=error_msg)
            
        
        
        
        
