from sqlalchemy import Select, select, or_, func
from sqlalchemy.dialects.postgresql import insert

from app.infrastructure.db.repositories.sqlalchemy_base import SqlAlchemyRepository
from app.infrastructure.db.repositories.upsert_mixin import TrueConfUpsertMixin

from app.infrastructure.db.db_models import ConferenceDB
from app.infrastructure.trueconf.mappers.conference import TrueConfConferenceMapper
from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter

class ConferenceRepository(SqlAlchemyRepository[ConferenceDB, str], TrueConfUpsertMixin):
    model = ConferenceDB
    tc_mapper = TrueConfConferenceMapper()
    
    def base_query(self):
        return select(ConferenceDB)
    
    def _apply_filter( self, stmt, filter: ConferencesTableFilter):
        if filter.q:
            pattern = f"%{filter.q.strip()}%"
            stmt = stmt.where(
                or_(
                ConferenceDB.topic.ilike(pattern),
                ConferenceDB.id.ilike(pattern),
                )
            )
        
        return stmt
    
    async def list_conferences_page(self, *, filter: ConferencesTableFilter, limit: int, offset: int):
        base = self._apply_filter(self.base_query(), filter)
        return await self.list_page_table(
            base=base,
            limit=limit,
            offset=offset,
            order_by=ConferenceDB.created_at,
        )
        
    async def list_table_page(self, *, filter, limit, offset):
        return await self.list_conferences_page(filter=filter, limit=limit, offset=offset)        