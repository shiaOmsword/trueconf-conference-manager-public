from app.infrastructure.db.repositories.conferences.conferences_repo import ConferenceRepository
from app.infrastructure.db.repositories.conferences.conferences_filer_schemas import ConferencesTableFilter

from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceOut
from app.infrastructure.db.table_query import TableQuery


class ConferencesTableQuery(TableQuery[ConferencesTableFilter, object, ConferenceOut]):  # Row-type лучше ConferenceDB
    def __init__(self, repo: ConferenceRepository):
        super().__init__(
            repo=repo,
            mapper=lambda r: ConferenceOut(**r.raw) if getattr(r, "raw", None) else None,
        )
