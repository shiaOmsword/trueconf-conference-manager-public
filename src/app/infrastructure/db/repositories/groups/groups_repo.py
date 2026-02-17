from sqlalchemy import select, or_, func
from app.infrastructure.db.repositories.sqlalchemy_base import SqlAlchemyRepository
from app.infrastructure.db.db_models import GroupDB

from app.infrastructure.db.repositories.upsert_mixin import TrueConfUpsertMixin
from sqlalchemy.dialects.postgresql import insert
from app.core.errors.repo import NotFoundError
from app.infrastructure.trueconf.mappers.group import TrueConfGroupMapper
from app.infrastructure.db.repositories.groups.groups_filter_schemas import GroupsTableFilter
class GroupRepository(SqlAlchemyRepository[GroupDB, str], TrueConfUpsertMixin):
    model = GroupDB
    tc_mapper = TrueConfGroupMapper()
    
    async def get(self, id:str) -> GroupDB:
        row = await super().get(id)
        if not row:
            raise NotFoundError("GROUP", id)
        return row
    
    async def before_create(self, obj: GroupDB) -> None:
        obj.display_name = obj.display_name.strip()

    def base_query(self):
        return select(GroupDB)  # сюда потом легко добавить soft-delete фильтр
    
    async def get_by_display_name(self, name: str) -> GroupDB | None:
        res = await self.session.execute(
            select(GroupDB).where(GroupDB.display_name == name)
        )
        return res.scalars().first()    
    
    async def get_display_name(self, id: str) -> str | None:
        res = await self.session.execute(
            select(GroupDB.display_name).where(GroupDB.id == id)
        )
        return res.scalars().first()
    
    def _apply_filter(self, stmt, filter: GroupsTableFilter):
        if filter.q:
            pattern = f"%{filter.q.strip()}%"
            stmt = stmt.where(or_(
                GroupDB.display_name.ilike(pattern),
                GroupDB.id.ilike(pattern),
            ))

        return stmt
        

    async def list_groups_page(self, *, filter:GroupsTableFilter, limit: int, offset: int):
        base = self._apply_filter(self.base_query(), filter)
        return await self.list_page_table(
            base=base,
            limit=limit,
            offset=offset,
            order_by=GroupDB.display_name,
        )

    async def list_table_page(self, *, filter, limit, offset):
        return await self.list_groups_page(filter=filter, limit=limit, offset=offset)
    