from pydantic import BaseModel, Field, field_validator
from fastapi import Form
from typing import Annotated

def parse_csv(value: str | None ) -> list[str]:
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]

class GroupIn(BaseModel):
    id: str = Field(..., min_length=1, max_length=128)
    display_name: str = Field(default="", max_length=255)
    rights: list[str] = Field(default_factory=list)
    call_id: str | None = None
    allowed_webtools: list[str] = Field(default_factory=list)
    description: str | None = None
    
class GroupCreate(GroupIn):
    @classmethod
    def as_form(
        cls,
        id: str = Form(""),
        display_name: str = Form(""),
        rights: Annotated[list[str] | None, Form()] = None,
        call_id: str | None = Form(None),
        description: str | None = Form(None),
        allowed_webtools: str = Form(""),
    ) -> "GroupCreate":
        rights_list = rights or []
        return cls(
            id=id,
            display_name=display_name,
            rights=rights_list,
            call_id=call_id,
            description=description,
            allowed_webtools=parse_csv(allowed_webtools),
        )

class GroupPatchIn(BaseModel):
    display_name: str | None = None
    rights: list[str] | None = None
    call_id: str | None = None
    allowed_webtools: list[str] | None = None
    description: str | None = None
    @classmethod
    def as_form(
        cls,
        display_name: Annotated[str | None, Form()] = None,
        rights: Annotated[list[str] | None, Form()] = None,
        call_id: str | None = Form(None),
        description: str | None = Form(None),
        allowed_webtools: str = Form(""),
    ) -> "GroupPatchIn":

        if display_name is not None:
            display_name = display_name.strip()
            if not display_name:
                display_name = None

        rights_list = None
        if rights is not None:
            rights_list = [r.strip() for r in rights if r and r.strip()]

        return cls(
            display_name=display_name,
            rights=rights_list,
            call_id=call_id,
            description=description,
            allowed_webtools=parse_csv(allowed_webtools),
        )
    
class GroupOut(GroupIn):
    pass
