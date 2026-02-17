# app/application/services/use_cases/conference_ff_schema.py
from __future__ import annotations

from pydantic import BaseModel, Field, ConfigDict

class RoleSpec(BaseModel):
    role: str = Field(..., description="Роль участника (из Roles или строковый код)")
    count: int = Field(..., ge=0, description="Сколько пользователей создать под роль")

class ConferenceInfo(BaseModel):
    model_config = ConfigDict(extra="ignore")

    c_name: str = Field(..., min_length=1)
    roles: list[RoleSpec] = Field(default_factory=list)

    # опционально, если у вас есть номер дела / префикс логина и т.п.
    case_number: str | None = None
    username_prefix: str | None = None
