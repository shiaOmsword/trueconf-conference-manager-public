from __future__ import annotations

from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field, ConfigDict, StringConstraints, model_validator
from fastapi import Form

ConferenceId = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=128,
    ),
]

UserId = Annotated[
    str,
    StringConstraints(min_length=1, max_length=64),
]

Topic = Annotated[
    str,
    StringConstraints(min_length=1, max_length=240),
]

ConferenceType = Literal[0, 1, 3]  # 0 all-on-screen, 1 video lecture, 3 role-based


class ConferenceCreateIn(BaseModel):
    """POST /conferences"""
    model_config = ConfigDict(extra="forbid")

    owner: UserId = Field(..., description="user_id владельца конференции")
    topic: Topic = Field(..., description="Тема/subject конференции")
    type: ConferenceType = Field(..., description="Режим конференции: 0/1/3")
    invitations: list[dict] = Field(...)
    @classmethod
    def as_form(
        cls,
        owner: str = Form(""),
        topic: str = Form(""),
        type: int = Form(""),
        invitations: list[dict] = [{}]
    ) -> "ConferenceCreateIn":
        return cls(
            owner=owner,
            topic=topic,
            type=type,
            invitations=invitations,
        )

class ConferenceUpdateIn(BaseModel):
    """
    PUT/PATCH /conferences/{conference_id}
    Минимально: даём менять только то, что вам нужно.
    """
    model_config = ConfigDict(extra="forbid")

    owner: Optional[UserId] = Field(default=None, description="Новый владелец (user_id)")
    topic: Optional[Topic] = Field(default=None, description="Новая тема")
    type: Optional[ConferenceType] = Field(default=None, description="Новый режим (если разрешено менять)")
    @classmethod
    def as_form(
        cls,
        owner: str | None = Form(None),
        topic: str | None  = Form(None),
        type: int | None  = Form(None),
    ) -> "ConferenceUpdateIn":
        return cls(
            owner=owner,
            topic=topic,
            type=type,
        )

class ConferenceOut(BaseModel):
    """
    Упрощённый ответ (чтобы хранить у себя и показывать в UI).
    Можно расширить позже.
    """
    model_config = ConfigDict(extra="ignore")  # TrueConf может вернуть много лишнего

    id: ConferenceId
    owner: UserId
    topic: str
    type: int
    state: Optional[str] = None
    created_at: Optional[int] = None
