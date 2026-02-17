from pydantic import BaseModel
from fastapi import Query

class ConferencesTableFilter(BaseModel):
    q: str | None = Query(default=None)
