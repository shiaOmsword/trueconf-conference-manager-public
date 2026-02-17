from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter
from app.infrastructure.db.repositories.groups.schemas_groups import GroupOut
from app.infrastructure.db.table_query import TableQuery


class GroupsTableQuery(TableQuery[GroupsTableFilter, object, GroupOut]):  # Row-type можно уточнить на GroupDB
    def __init__(self, repo: GroupRepository):
        super().__init__(
            repo=repo,
            mapper=lambda r: GroupOut(**r.raw) if getattr(r, "raw", None) else None,
        )
