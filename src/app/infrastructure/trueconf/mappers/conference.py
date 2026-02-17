# app/infrastructure/trueconf/mappers/conference.py
from __future__ import annotations

from typing import Any, Mapping

from .base import TrueConfMapper, UpsertSpec, PayloadError


class TrueConfConferenceMapper(TrueConfMapper):
    spec = UpsertSpec(
        pk="id",
        columns=(
            "id",
            "owner",
            "topic",
            "type",
            "state",
            "created_at",
            "url",
            "webclient_url",
            "tags",
            "rights",
            "raw",
        ),
    )

    def normalize(self, data: Mapping[str, Any]) -> dict[str, Any]:
        conf_id = data.get("id")
        if not conf_id:
            raise PayloadError(f"TrueConf conference payload without id: {dict(data)}")

        owner = data.get("owner")
        if not owner:
            # у тебя в БД owner NOT NULL — лучше падать, чем сохранять мусор
            raise PayloadError(f"TrueConf conference payload without owner: {dict(data)}")

        topic = (data.get("topic") or "").strip() or conf_id

        conf_type = data.get("type")
        if conf_type is None:
            raise PayloadError(f"TrueConf conference payload without type: {dict(data)}")

        # нормализуем списки/объекты
        tags = data.get("tags") or []
        if not isinstance(tags, list):
            tags = [str(tags)]

        rights = data.get("rights")
        if rights is not None and not isinstance(rights, dict):
            # иногда API может вернуть []/null, на всякий
            rights = None

        return {
            "id": conf_id,
            "owner": owner,
            "topic": topic,
            "type": int(conf_type),

            "state": data.get("state"),
            "created_at": data.get("created_at"),

            "url": data.get("url"),
            "webclient_url": data.get("webclient_url"),

            "tags": tags,
            "rights": rights,

            "raw": dict(data),  # замораживаем исходный payload
        }
