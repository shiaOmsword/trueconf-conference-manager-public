# groups_service.py
from app.infrastructure.db.repositories.groups.schemas_groups import GroupCreate, GroupPatchIn, GroupOut
from app.infrastructure.db.pagination import PageParams, PageResult
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter

from app.application.services.groups.use_cases.create_group import CreateGroupUseCase
from app.application.services.groups.use_cases.update_group import UpdateGroupUseCase
from app.application.services.groups.use_cases.delete_group import DeleteGroupUseCase
from app.application.services.groups.use_cases.get_group import GetGroupUseCase
from app.application.services.groups.use_cases.list_groups import ListGroupUseCase
from app.application.services.groups.use_cases.get_groups_table_page import GetGroupsTablePageUseCase
class GroupService:
    def __init__(
        self,
        *,
        create_uc:CreateGroupUseCase,
        update_uc:UpdateGroupUseCase,
        delete_uc:DeleteGroupUseCase,
        get_uc:GetGroupUseCase,
        list_uc:ListGroupUseCase,
        table_uc:GetGroupsTablePageUseCase,
    ):
        self.get_uc = get_uc
        self.create_uc = create_uc
        self.update_uc = update_uc
        self.delete_uc = delete_uc
        self.list_uc = list_uc
        self.table_uc = table_uc
        
    async def get_group(self, group_id: str) -> GroupOut:
        return await self.get_uc.execute(group_id)

    async def get_groups_list(self) -> list[GroupOut]:
        return await self.list_uc.execute()
    
    async def get_groups_table_page(self, *, filter: GroupsTableFilter, page: PageParams) -> PageResult[GroupOut]:
        return await self.table_uc.execute(filter=filter, page=page)
    
    async def create_group (self, payload: GroupCreate) -> GroupOut:
        return await self.create_uc.execute(payload)

    async def edit_group (self, group_id: str, payload: GroupPatchIn) -> GroupOut:
        return await self.update_uc.execute(group_id, payload)

    async def delete_group(self, group_id: str) -> dict:
        return await self.delete_uc.execute(group_id)
