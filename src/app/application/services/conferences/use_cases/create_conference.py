from app.core.errors.service import ServiceError
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter
from app.application.services.conferences.post_effects import ConferencesPostEffects

from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceCreateIn, ConferenceOut

class CreateConferenceUseCase:
    def __init__(
        self, 
        tc_confs: TrueConfConferencesGateway, 
        writer: ConferencesProjectionWriter,
        effects: ConferencesPostEffects,
    ) -> None:
        self.tc_confs = tc_confs
        self.writer = writer
        self.effects = effects
        
    
    async def execute(self, payload:ConferenceCreateIn)-> ConferenceOut:
        data = payload.model_dump(exclude_none=True)
        
        data["invitations"] = [{
            "id": data["owner"],
            "display_name" :"rac_admin",
        }]
        # TODO валидация данных, чистка полей
        
        try:
            tc_created = await self.tc_confs.create(data)
            conf_id = tc_created["id"]
            
            try: 
                await self.writer.upsert_one(tc_created)
                await self.effects.conference_changed(conf_id)
        
                return ConferenceOut(**tc_created)
            except Exception as db_error:
                error_msg = f"Failed to save conference {conf_id} to DB: {db_error}"
                raise ServiceError (code="421", message=error_msg)
            
        except Exception as tc_e:
            error_msg = f"Error while creating conference in TrueConf: {str(tc_e)}"
            raise ServiceError(code="422", message=error_msg)
        
        
        
        
        
    
