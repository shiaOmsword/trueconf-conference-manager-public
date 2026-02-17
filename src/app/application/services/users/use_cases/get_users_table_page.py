from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
from app.infrastructure.db.pagination import PageParams, PageResult
from app.infrastructure.db.repositories.users.users_schemas import UserOut
from app.application.services.users.queries.users_table_query import UsersTableQuery
from app.application.services.users.policies.refresh_on_empty_policy import RefreshOnEmptyUsersPolicy

class GetUsersTablePageUseCase:
    def __init__(self, *, query: UsersTableQuery, refresh_policy: RefreshOnEmptyUsersPolicy):
        self.query = query
        self.refresh_policy = refresh_policy

    async def execute(self, *, filter: UsersTableFilter, page: PageParams) -> PageResult[UserOut]:
        result = await self.query.fetch(filter=filter, page=page)

        refreshed = await self.refresh_policy.maybe_refresh(filter=filter, result_total=result.total)
        if refreshed:
            result = await self.query.fetch(filter=filter, page=page)

        return result
