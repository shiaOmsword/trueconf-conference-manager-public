from pydantic import BaseModel
from fastapi import Query

class GroupsTableFilter(BaseModel):
    q: str | None = Query(default=None)