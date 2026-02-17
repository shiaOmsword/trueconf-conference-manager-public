from sqlalchemy import select, or_, func
from sqlalchemy.dialects.postgresql import insert

from app.infrastructure.db.repositories.sqlalchemy_base import SqlAlchemyRepository
from app.infrastructure.db.db_models import UserDB
from app.infrastructure.db.repositories.upsert_mixin import TrueConfUpsertMixin
from app.infrastructure.trueconf.mappers.user import TrueConfUserMapper
from app.infrastructure.db.repositories.users.users_filter_schemas import UsersTableFilter
class UserRepository(SqlAlchemyRepository[UserDB, str], TrueConfUpsertMixin):
    model = UserDB
    tc_mapper = TrueConfUserMapper()

    def base_query(self):
        return select(UserDB)

    async def get_by_login_name(self, login_name: str) -> UserDB | None:
        res = await self.session.execute(
            select(UserDB).where(UserDB.login_name == login_name)
        )
        return res.scalars().first()

    async def get_by_email(self, email: str) -> UserDB | None:
        res = await self.session.execute(
            select(UserDB).where(UserDB.email == email)
        )
        return res.scalars().first()
    
    def _apply_filter(self, stmt, filter: UsersTableFilter):
        term = (filter.q_search or filter.q)
        if term:
            pattern = f"%{term.strip()}%"
            stmt = stmt.where(or_(
                UserDB.login_name.ilike(pattern),
                UserDB.display_name.ilike(pattern),
                UserDB.email.ilike(pattern),
            ))

        if filter.is_active is not None:
            stmt = stmt.where(UserDB.is_active == filter.is_active)

        if filter.groups:
            gid = filter.groups.strip()
            stmt = stmt.where(or_(
                UserDB.groups.contains([{"id": gid}]),
                UserDB.groups.contains([gid]),
            ))

        return stmt
    
    async def list_users_page(self, *, filter: UsersTableFilter, limit: int, offset: int):
        base = self._apply_filter(self.base_query(), filter)
        return await self.list_page_table(
            base=base,
            limit=limit,
            offset=offset,
            order_by=UserDB.login_name,
        )

    async def list_table_page(self, *, filter, limit, offset):
        return await self.list_users_page(filter=filter, limit=limit, offset=offset)
    
    async def get_list_users_for_search(self, *, filter: UsersTableFilter, limit: int = 10) -> list[UserDB]:
        stmt = self._apply_filter(self.base_query(), filter)
        stmt = stmt.order_by(UserDB.login_name).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())