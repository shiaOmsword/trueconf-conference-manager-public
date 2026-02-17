

from app.infrastructure.cache.policy import CachePolicy
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway

from app.application.services.groups.projection_writer import GroupsProjectionWriter

from app.core.errors.repo import NotFoundError
from app.infrastructure.db.repositories.groups.schemas_groups import GroupOut
from app.infrastructure.db.db_models import GroupDB


class GetGroupUseCase:
    def __init__(
        self,
        *,
        repo:GroupRepository,
        tc_groups:TrueConfGroupsGateway,
        cache:CachePolicy,
        writer:GroupsProjectionWriter,
        ttl_item:int,
    ):
        self.repo = repo
        self.tc_groups = tc_groups
        self.cache = cache
        self.writer = writer
        self.ttl_item = ttl_item
    
    async def execute(self, group_id: str) -> GroupOut:
        async def from_db() -> GroupOut:
            row: GroupDB | None = await self.repo.get(group_id)
            if not row or not row.raw:
                raise NotFoundError(f"Group {group_id} not found in DB")
            return GroupOut(**row.raw)
        
        async def refresh() -> GroupOut:
            tc_group = await self.tc_groups.get(group_id)
            await self.writer.upsert_one(tc_group)
            return GroupOut(**tc_group)
        
        return await self.cache.cached_item(
            entity="groups",
            entity_id=group_id,
            ttl=self.ttl_item,
            from_db=from_db,
            refresh=refresh,
        )        

        
