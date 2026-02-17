# app/infrastructure/trueconf/mappers/user.py
from __future__ import annotations
from typing import Any, Mapping
from .base import TrueConfMapper, UpsertSpec, PayloadError


class TrueConfUserMapper(TrueConfMapper):
    spec = UpsertSpec(
        pk="id",
        columns=(
            "id","uid","avatar","login_name","email","display_name",
            "first_name","last_name","middle_name",
            "company","branch","address","department","job_title","manager",
            "groups","mobile_phone","work_phone","home_phone",
            "is_active","status","raw",
        ),
    )

    def normalize(self, data: Mapping[str, Any]) -> dict[str, Any]:
        user_id = data.get("id")
        if not user_id:
            raise PayloadError(f"TrueConf user payload without id: {dict(data)}")

        login_name = data.get("login_name") or ""
        return {
            "id": user_id,
            "uid": data.get("uid"),
            "avatar": data.get("avatar"),

            "login_name": login_name,
            "email": data.get("email") or "",
            "display_name": data.get("display_name") or login_name,

            "first_name": data.get("first_name") or "",
            "last_name": data.get("last_name") or "",
            "middle_name": data.get("middle_name") or "",

            "company": data.get("company") or "",
            "branch": data.get("branch") or "",
            "address": data.get("address") or "",
            "department": data.get("department") or "",
            "job_title": data.get("job_title") or "",
            "manager": data.get("manager") or "",

            "groups": data.get("groups") or [],

            "mobile_phone": data.get("mobile_phone") or "",
            "work_phone": data.get("work_phone") or "",
            "home_phone": data.get("home_phone") or "",

            "is_active": data.get("is_active", 1),
            "status": data.get("status", 0),

            "raw": dict(data),
        }
