from app.core.errors.service import ServiceError
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter
from app.application.services.conferences.post_effects import ConferencesPostEffects

from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceUpdateIn, ConferenceOut

class UpdateConferenceUseCase:
    def __init__(
        self,
        *,
        repo: ConferenceRepository,
        tc_confs: TrueConfConferencesGateway,
        writer: ConferencesProjectionWriter,
        effects: ConferencesPostEffects,
    ) -> None:
        self.repo = repo
        self.tc_confs = tc_confs
        self.writer = writer
        self.effects = effects
    
    async def execute(self, *, c_id:str, payload: ConferenceUpdateIn) -> ConferenceOut:
        data = payload.model_dump(exclude_none=True)
        try:
            tc_updated = await self.tc_confs.edit(c_id, data)
            tc_updated = await self.tc_confs.get(c_id)
            try:
                await self.writer.upsert_one(tc_updated)
            except Exception as e:
                error_msg = f"Error while editing conference in DB {str(e)}"
                raise ServiceError(code="422", message=error_msg)

            await self.effects.conference_changed(c_id)
            
            return ConferenceOut(**tc_updated)
        
        except Exception as e:
            error_msg = f"Error while editing conference in {str(e)}"
            raise ServiceError(code="422", message=error_msg)
        
        
