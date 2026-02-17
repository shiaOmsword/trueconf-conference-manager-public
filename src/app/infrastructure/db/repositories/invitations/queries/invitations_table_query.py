from app.infrastructure.db.repositories.invitations.invitations_repo import InvitationRepository
from app.infrastructure.db.repositories.invitations.invitations_filter_schema import InvitationsTableFilter
from app.infrastructure.db.repositories.invitations.invitations_schemas import InvitationOut
from app.infrastructure.db.table_query import TableQuery

class InvitationsTableQuery(TableQuery[InvitationsTableFilter, object, InvitationOut]):  # Row-type лучше ConferenceDB
    def __init__(self, repo: InvitationRepository):
        super().__init__(
            repo=repo,
            mapper=lambda r: InvitationOut(**r.raw) if getattr(r, "raw", None) else None,
        )