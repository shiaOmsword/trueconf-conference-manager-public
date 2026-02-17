from app.infrastructure.db.pagination import PageParams, PageResult
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter

from app.infrastructure.db.repositories.groups.schemas_groups import GroupOut
from app.infrastructure.db.repositories.groups.queries.grous_table_query import GroupsTableQuery

from app.application.services.groups.policies.refresh_on_empty_policy import RefreshOnEmptyGroupsPolicy

class GetGroupsTablePageUseCase:
    def __init__(
        self, 
        *, 
        query: GroupsTableQuery,
        refresh_policy: RefreshOnEmptyGroupsPolicy
    ):
        self.query = query
        self.refresh_policy = refresh_policy

    async def execute(self, *, filter: GroupsTableFilter, page: PageParams) -> PageResult[GroupOut]:
        result = await self.query.fetch(filter=filter, page=page)

        refreshed = await self.refresh_policy.maybe_refresh(filter=filter, result_total=result.total)
        if refreshed:
            result = await self.query.fetch(filter=filter, page=page)

        return result
