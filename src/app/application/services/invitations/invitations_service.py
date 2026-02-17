from fastapi import Depends
from app.infrastructure.db.pagination import PageParams, PageResult

from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationsCreateIn, InvitationUpdateIn, InvitationOut
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter

from app.application.services.invitations.use_cases.get_invitation import GetInvitationUseCase
from app.application.services.invitations.use_cases.list_invitations import ListInvitationUseCase
from app.application.services.invitations.use_cases.list_table_invitations import GetInvitationsTablePageUseCase
from app.application.services.invitations.use_cases.create_invitation import CreateInvitationUseCase
from app.application.services.invitations.use_cases.delete_invitation import DeleteInvitationUseCase
class InvitationService:
    def __init__(
        self,
        *,
        get_uc:GetInvitationUseCase,
        list_uc:ListInvitationUseCase,
        table_uc:GetInvitationsTablePageUseCase,
        create_uc: CreateInvitationUseCase,
        delete_uc: DeleteInvitationUseCase
    ):
        self.get_uc = get_uc
        self.list_uc = list_uc
        self.table_uc = table_uc
        self.create_uc = create_uc
        self.delete_uc = delete_uc

    async def get_invitation (self, conf_id:str, invite_id:str) -> InvitationOut:
        return await self.get_uc.execute(conf_id, invite_id)
    
    async def get_invitations_list(self, conf_id:str) -> list[InvitationOut]:
        return await self.list_uc.execute(conf_id)

    async def add_user_to_conference(self, conf_id: str, user_id:str) -> InvitationOut:
        return await self.create_uc.execute(conf_id, user_id)    
    
    async def delete_user_invitation(self, *, conf_id:str, tc_user_id:str) -> dict:
        return await self.delete_uc.execute(conf_id, tc_user_id= tc_user_id)
    
    # ! Эту функцию нужно дебажить, непонятно как она себе поведет при запросе, так как возможно не везде прокинуты id
    #async def get_invitations_table_page(self, *, filter: InvitationsTableFilter, page: PageParams, conf_id:str) -> PageResult[InvitationOut]:
    #    return await self.table_uc.execute(filter=filter, page=page, conf_id=conf_id)    