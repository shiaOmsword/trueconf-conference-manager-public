# app/infrastructure/trueconf/mappers/invitation.py
from __future__ import annotations

from typing import Any, Mapping

from .base import TrueConfMapper, UpsertSpec, PayloadError


class TrueConfInvitationMapper(TrueConfMapper):
    """
    Нормализует Invitation (полный), но хранит базовые поля + raw_user/raw.
    Важно: conference_id сюда должен прокидывать вызывающий код (контекст).
    """

    spec = UpsertSpec(
        pk="id",
        columns=(
            "conference_id",
            "user_id",
            "display_name",
            "participant_type",
            "is_owner",
            "translator",
            "raw_user",
            "raw",
        ),
    )

    def normalize(self, data: Mapping[str, Any]) -> dict[str, Any]:
        # conference_id должен быть добавлен снаружи
        conf_id = data.get("conference_id")
        if not conf_id:
            raise PayloadError(f"Invitation payload without conference_id: {dict(data)}")

        user_id = data.get("id")
        if not user_id:
            raise PayloadError(f"Invitation payload without id: {dict(data)}")

        # ObjectUser-часть (uid/email/groups/phones/...) кладём как raw_user
        raw_user = dict(data)

        return {
            "conference_id": conf_id,
            "user_id": user_id,
            "display_name": data.get("display_name"),
            "participant_type": data.get("type"),
            "is_owner": data.get("is_owner"),
            "translator": data.get("translator"),
            "raw_user": raw_user,
            "raw": dict(data),
        }
