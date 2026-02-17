from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
from app.infrastructure.db.pagination import PageParams, PageResult
from app.infrastructure.db.repositories.users.users_schemas import UserOut
from app.infrastructure.db.table_query import TableQuery

class UsersTableQuery(TableQuery[UsersTableFilter, object, UserOut]):
    def __init__(self, repo: UserRepository):
        super().__init__(
            repo=repo,
            mapper= lambda r: UserOut(**r.raw) if getattr(r, "raw", None) else None,
        )
