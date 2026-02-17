
from app.infrastructure.cache.policy import CachePolicy
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway

from app.application.services.groups.projection_writer import GroupsProjectionWriter

from app.core.errors.repo import NotFoundError
from app.infrastructure.db.repositories.groups.schemas_groups import GroupOut
from app.infrastructure.db.db_models import GroupDB
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter

class ListGroupUseCase:
    def __init__(
        self,
        *,
        repo:GroupRepository,
        tc_groups:TrueConfGroupsGateway,
        cache:CachePolicy,
        writer:GroupsProjectionWriter,
        ttl_list:int,
    ):
        self.repo = repo
        self.tc_groups = tc_groups
        self.cache = cache
        self.writer = writer
        self.ttl_list = ttl_list
    
    async def execute(self) -> list[GroupOut]:
        async def from_db() -> list[GroupOut]:
            page = await self.repo.list_page(limit=50, offset=0)
            return [GroupOut(**r.raw) for r in page.items]
        
        async def refresh() -> list[GroupOut]:
            groups = await self.tc_groups.list()
            await self.writer.upsert_many(groups)
            return [GroupOut(**g) for g in groups]
        
        return await self.cache.cached_list(
            entity="groups",
            ttl=self.ttl_list,
            from_db=from_db,
            refresh=refresh,
        )