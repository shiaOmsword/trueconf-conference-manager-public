from app.infrastructure.db.pagination import PageParams, PageResult

from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter
from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceOut
from app.infrastructure.db.repositories.conferences.queries.conferences_table_query import ConferencesTableQuery

from app.application.services.conferences.policies.refresh_on_empty_policy import RefreshOnEmptyConferencesPolicy

class GetConferencesTablePageUseCase:
    def __init__(
        self,
        *,
        query: ConferencesTableQuery,
        refresh_policy: RefreshOnEmptyConferencesPolicy
    ):
        self.query = query
        self.refresh_policy = refresh_policy
        
    async def execute(
        self,
        *,
        filter: ConferencesTableFilter,
        page: PageParams,
    ) -> PageResult[ConferenceOut]:
        result = await self.query.fetch(filter=filter, page=page)
        
        refreshed = await self.refresh_policy.maybe_refresh(filter=filter, result_total = result.total)
        if refreshed:
            result = await self.query.fetch(filter=filter, page=page)
        
        return result