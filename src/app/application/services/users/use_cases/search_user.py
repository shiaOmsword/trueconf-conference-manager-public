from app.infrastructure.db.db_models import UserDB
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.db.repositories.users.users_schemas import UserOut
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.cache.policy import CachePolicy
from app.application.services.users.projection_writer import UsersProjectionWriter
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
from app.core.errors.repo import NotFoundError


class SearchUserUseCase:
    def __init__(
        self,
        *,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        writer: UsersProjectionWriter,
    ):
        self.repo = repo
        self.tc_users = tc_users
        self.writer = writer
        
    async def execute(self, filter: UsersTableFilter) -> list[UserOut]:
        users = await self.repo.get_list_users_for_search(filter=filter, limit=10)
        if users:
            return [UserOut.model_validate(u,  from_attributes=True) for u in users]  # pydantic v2
        
        # если репо будет пустой, ну мало ли, можно попробовать поискать в trueconf 
        #tc_users = await self.tc_users.list()
        #await self.writer.upsert_many(tc_users)
        #return [UserOut(**u) for u in tc_users]
        return []
        
