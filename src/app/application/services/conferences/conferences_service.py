from app.infrastructure.db.pagination import PageParams, PageResult

from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceCreateIn, ConferenceUpdateIn, ConferenceOut
from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter

from app.application.services.conferences.use_cases.get_conference import GetConferenceUseCase
from app.application.services.conferences.use_cases.list_conferences import ListConferenceUseCase
from app.application.services.conferences.use_cases.list_table_page_conferences import GetConferencesTablePageUseCase

from app.application.services.conferences.use_cases.create_conference import CreateConferenceUseCase
from app.application.services.conferences.use_cases.delete_conference import DeleteConferenceUseCase
from app.application.services.conferences.use_cases.edit_conference import UpdateConferenceUseCase
class ConferenceService:
    def __init__(
        self,
        *,
        get_uc:GetConferenceUseCase,
        list_uc:ListConferenceUseCase,
        table_uc:GetConferencesTablePageUseCase,
        create_uc: CreateConferenceUseCase,
        delete_uc: DeleteConferenceUseCase,
        update_uc: UpdateConferenceUseCase
    ):
        self.get_uc = get_uc
        self.list_uc = list_uc
        self.table_uc = table_uc
        self.create_uc = create_uc
        self.delete_uc = delete_uc
        self.update_uc = update_uc
    
    async def get_conference(self, c_id: str) -> ConferenceOut:
        return await self.get_uc.execute(c_id)
    
    async def get_conferences_list(self) -> list[ConferenceOut]:
        return await self.list_uc.execute()
    
    async def get_conferences_table_page(self, *, filter:ConferencesTableFilter, page: PageParams) -> PageResult[ConferenceOut]:
        return await self.table_uc.execute(filter=filter, page=page)
    
    async def create_conference(self, *, payload: ConferenceCreateIn) -> ConferenceOut:
        return await self.create_uc.execute(payload=payload)
    
    async def delete_conference(self, *, c_id:str) -> ConferenceOut:
        return await self.delete_uc.execute(c_id)
    
    async def update_conference(self, *, c_id:str, payload: ConferenceUpdateIn) -> ConferenceOut:
        return await self.update_uc.execute(c_id=c_id, payload=payload)
    
    