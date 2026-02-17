from __future__ import annotations

from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

UserInviteId = Annotated[str, StringConstraints(min_length=1, max_length=64)]
DisplayName = Annotated[str, StringConstraints(min_length=1, max_length=64)]

ParticipantType = Literal["user", "custom"]

class TranslatorObj(BaseModel):
    model_config = ConfigDict(extra="allow")  # TrueConf может расширить поля
    languages: Optional[list[str]] = None
    
class InvitationMini(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UserInviteId
    display_name: Optional[DisplayName] = None
    translator: Optional[TranslatorObj] = None  # может быть null    


# ? Возможно понадобиться as form для create, update запросов.
class InvitationsCreateIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invitations: list[InvitationMini] = Field(..., min_length=1)
    
        
class InvitationUpdateIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: Optional[DisplayName] = None
    translator: Optional[TranslatorObj] = None

class InvitationOut(BaseModel):
    model_config = ConfigDict(extra="allow")  # uid/email/groups/etc. могут прилетать

    id: UserInviteId
    display_name: Optional[DisplayName] = None

    is_owner: Optional[bool] = None
    type: Optional[ParticipantType] = None

    translator: Optional[TranslatorObj] = None
    
class InvitationsOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    conference_id: str
    invitations: list[InvitationOut]    
    