from app.infrastructure.db.pagination import PageParams, PageResult

from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationOut
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter
from app.infrastructure.db.repositories.invitations.queries.invitations_table_query import InvitationsTableQuery
from app.application.services.invitations.policies.refresh_on_empty_policy import RefreshOnEmptyInvitationsPolicy
class GetInvitationsTablePageUseCase:
    def __init__(
        self,
        *,
        query: InvitationsTableQuery,
        refresh_policy: RefreshOnEmptyInvitationsPolicy
    ):
        self.query = query
        self.refresh_policy = refresh_policy

    async def execute(self, filter:InvitationsTableFilter, page: PageParams, conf_id:str) -> PageResult[InvitationOut]:
        result = await self.query.fetch(filter=filter, page=page)
        
        refreshed = await self.refresh_policy.maybe_refresh(filter=filter, result_total = result.total,conf_id=conf_id)
        
        if refreshed:
            result = await self.query.fetch(filter=filter, page=page)
        
        return result