from app.infrastructure.db.repositories.users.users_schemas import UserCreate, UserOut, UserPatchIn
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
from app.infrastructure.db.pagination import PageParams, PageResult

from app.application.services.users.use_cases.create_user import CreateUserUseCase
from app.application.services.users.use_cases.update_user import UpdateUserUseCase
from app.application.services.users.use_cases.delete_user import DeleteUserUseCase
from app.application.services.users.use_cases.get_user import GetUserUseCase
from app.application.services.users.use_cases.list_users import ListUsersUseCase
from app.application.services.users.use_cases.get_users_table_page import GetUsersTablePageUseCase

from app.application.services.users.use_cases.search_user import SearchUserUseCase
class UserService:
    def __init__(
        self,
        *,
        create_uc: CreateUserUseCase,
        update_uc: UpdateUserUseCase,
        delete_uc: DeleteUserUseCase,
        get_uc: GetUserUseCase,
        list_uc: ListUsersUseCase,
        table_uc: GetUsersTablePageUseCase,
        search_uc: SearchUserUseCase,
    ):
        self.create_uc = create_uc
        self.update_uc = update_uc
        self.delete_uc = delete_uc
        self.get_uc = get_uc
        self.list_uc = list_uc
        self.table_uc = table_uc
        self.search_uc = search_uc

    async def get_user(self, user_id: str) -> UserOut:
        return await self.get_uc.execute(user_id)

    async def get_users_list(self) -> list[UserOut]:
        return await self.list_uc.execute()

    async def get_users_table_page(self, *, filter: UsersTableFilter, page: PageParams) -> PageResult[UserOut]:
        return await self.table_uc.execute(filter=filter, page=page)

    async def create_user(self, payload: UserCreate) -> UserOut:
        return await self.create_uc.execute(payload)

    async def edit_user(self, user_id: str, payload: UserPatchIn) -> UserOut:
        return await self.update_uc.execute(user_id, payload)

    async def delete_user(self, user_id: str) -> dict:
        return await self.delete_uc.execute(user_id)
    
    async def search_user(self, *, filter:UsersTableFilter) -> list[UserOut]:
        return await self.search_uc.execute(filter=filter)
