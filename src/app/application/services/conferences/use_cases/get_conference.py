from app.core.errors.repo import NotFoundError
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceOut
from app.infrastructure.db.db_models import ConferenceDB
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter

class GetConferenceUseCase:
    def __init__(
        self, 
        *,
        repo: ConferenceRepository,
        tc_conferences: TrueConfConferencesGateway,
        cache: CachePolicy,
        writer: ConferencesProjectionWriter,
        ttl_item: int,
    ):
        self.repo = repo
        self.tc_conferences = tc_conferences
        self.cache = cache
        self.writer = writer
        self.ttl_item = ttl_item
    
    async def execute(self, conference_id: str) -> ConferenceOut:
        async def from_db() -> ConferenceOut:
            row: ConferenceDB | None = await self.repo.get(conference_id)
            if not row or not row.raw:
                raise NotFoundError(f"Conference {conference_id} not found in DB")
            return ConferenceOut(**row.raw)
        
        async def refresh() -> ConferenceOut:
            tc_conference = await self.tc_conferences.get(conference_id)
            await self.writer.upsert_one(tc_conference)
            return ConferenceOut(**tc_conference)
        
        return await self.cache.cached_item(
            entity="conferences",
            entity_id=conference_id,
            ttl = self.ttl_item,
            from_db = from_db,
            refresh= refresh,
        )


