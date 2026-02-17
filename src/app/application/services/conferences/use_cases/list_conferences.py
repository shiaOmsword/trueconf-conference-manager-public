from app.core.errors.repo import NotFoundError
from app.infrastructure.cache.policy import CachePolicy

from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.trueconf.gateways.conferences_gateway import TrueConfConferencesGateway
from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceOut
from app.infrastructure.db.db_models import ConferenceDB
from app.application.services.conferences.projection_writer import ConferencesProjectionWriter

class ListConferenceUseCase:
    def __init__(
        self, 
        *,
        repo: ConferenceRepository,
        tc_conferences: TrueConfConferencesGateway,
        cache: CachePolicy,
        writer: ConferencesProjectionWriter,
        ttl_list: int,
    ):
        self.repo = repo
        self.tc_conferences = tc_conferences
        self.cache = cache
        self.writer = writer
        self.ttl_list = ttl_list
    
    async def execute(self) -> list[ConferenceOut]:
        async def from_db() -> list[ConferenceOut]:
            page = await self.repo.list_page(limit=50, offset=0)
            return [ConferenceOut(**r.raw) for r in page.items]
        
        
        async def refresh() -> ConferenceOut:
            conferences = await self.tc_conferences.list()
            await self.writer.upsert_many(conferences)
            return [ConferenceOut(**c) for c in conferences]

        return await self.cache.cached_list(
            entity="conferences",
            ttl = self.ttl_list,
            from_db = from_db,
            refresh= refresh,
        )


