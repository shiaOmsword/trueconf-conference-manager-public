from sqlalchemy import Select, select, or_, func
from sqlalchemy.dialects.postgresql import insert

from app.infrastructure.db.repositories.sqlalchemy_base import SqlAlchemyRepository
from app.infrastructure.db.repositories.upsert_mixin import TrueConfUpsertMixin

from app.infrastructure.db.db_models import ConferenceInvitationDB
from app.infrastructure.trueconf.mappers.invitation import TrueConfInvitationMapper
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter

class InvitationRepository(SqlAlchemyRepository[ConferenceInvitationDB, str], TrueConfUpsertMixin):
    model = ConferenceInvitationDB
    tc_mapper = TrueConfInvitationMapper()
    
    def base_query(self):
        return select(ConferenceInvitationDB) 
    
    async def get_by_user_id(self, user_id:str):
        res = await self.session.execute(
            select(ConferenceInvitationDB).where(ConferenceInvitationDB.user_id == user_id)
        )
        return res.scalars().first()

    def _apply_filter(self, stmt, filter: InvitationsTableFilter):
        ...
        
        return stmt

    async def list_invitations_page(self, *, filter: InvitationsTableFilter, limit: int, offset: int):
        base = self._apply_filter(self.base_query(), filter)
        return await self.list_page_table(
            base=base,
            limit=limit,
            offset=offset,
            order_by=None,
        )
    
    async def list_table_page(self, *, filter, limit, offset):
        return await self.list_invitations_page(filter=filter, limit=limit, offset=offset)