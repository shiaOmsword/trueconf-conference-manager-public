# app/infrastructure/trueconf/mappers/group.py
from __future__ import annotations
from typing import Any, Mapping
from .base import TrueConfMapper, UpsertSpec, PayloadError


class TrueConfGroupMapper(TrueConfMapper):
    spec = UpsertSpec(
        pk="id",
        columns=("id", "display_name", "rights", "call_id", "allowed_webtools", "description", "raw"),
    )

    def normalize(self, data: Mapping[str, Any]) -> dict[str, Any]:
        group_id = data.get("id")
        if not group_id:
            raise PayloadError(f"TrueConf group payload without id: {dict(data)}")

        display_name = data.get("display_name") or group_id

        return {
            "id": group_id,
            "display_name": display_name,
            "rights": data.get("rights") or [],
            "call_id": data.get("call_id"),
            "allowed_webtools": data.get("allowed_webtools") or [],
            "description": data.get("description"),
            "raw": dict(data),  # важно: заморозить текущий payload
        }
