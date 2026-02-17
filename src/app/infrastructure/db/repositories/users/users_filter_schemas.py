from pydantic import BaseModel
from fastapi import Query

class UsersTableFilter(BaseModel):
    q: str | None = Query(default=None)
    is_active: int | None = Query(default=None)
    groups: str | None = Query(default=None)
    q_search: str | None = Query(default=None)