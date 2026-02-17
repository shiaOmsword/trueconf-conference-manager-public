# app/application/services/use_cases/auto_create_conference.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from fastapi import Depends

from app.infrastructure.db.repositories.conferences.conferences_schemas import ConferenceCreateIn  # поправь путь импорта
from app.infrastructure.db.repositories.users.users_schemas import UserCreate    


from app.infrastructure.db.uow import UnitOfWork
from app.application.services.conferences.conferences_service import ConferenceService
from app.application.services.users.users_service import UserService
from app.application.services.invitations.invitations_service import InvitationService

from app.core.config import settings
from app.api.deps import (
    get_uow,
    get_conference_service,
    get_user_service,
    get_invitation_service,
)

from app.application.services.use_cases.conference_ff_schema import ConferenceInfo, RoleSpec
from app.core.constants import Roles
from app.core.utils.security import generate_password


@dataclass(slots=True)
class ManagerService:
    uow: UnitOfWork
    user_svc: UserService
    conf_svc: ConferenceService
    inv_svc: InvitationService


def get_manager_service(
    *,
    uow: UnitOfWork = Depends(get_uow),
    user_svc: UserService = Depends(get_user_service),
    conf_svc: ConferenceService = Depends(get_conference_service),
    inv_svc: InvitationService = Depends(get_invitation_service),
) -> ManagerService:
    return ManagerService(uow=uow, user_svc=user_svc, conf_svc=conf_svc, inv_svc=inv_svc)


@dataclass(slots=True)
class CreatedParticipant:
    role: str
    user_id: str
    display_name: str | None
    invite_link: str | None
    password: str


@dataclass(slots=True)
class OrchestrationResult:
    conference_id: str
    conference_name: str
    participants: list[CreatedParticipant]


class AutoCreateAndFillConferenceUseCase:
    def __init__(self, svc: ManagerService):
        self.svc = svc

    def _role_to_trueconf_role(self, role: str) -> str:
        return role.strip()

    def _prefix(self, conference_data: ConferenceInfo) -> str:
        prefix = (
            conference_data.username_prefix
            or conference_data.case_number
            or conference_data.c_name
        )
        return prefix.strip().replace(" ", "_").lower()

    def _build_login(self, *, prefix: str, role: str, idx: int) -> str:
        # login_name ограничен 32
        safe_role = role.lower().replace(" ", "_")
        base = f"{prefix}_{safe_role}_{idx:02d}".lower()
        return base[:32]

    def _build_password(self, login: str) -> str:
        # Для начала простая схема (потом можно рандом/политика)
        return f"{login}#123"

    def _build_email(self, login: str) -> str:
        return f"{login}@local.invalid"

    async def create_fullfill_conference(self, conference_data: ConferenceInfo) -> OrchestrationResult:
        prefix = self._prefix(conference_data)

        participants_out: list[CreatedParticipant] = []
        print("ROLES:", conference_data.roles)
        
        async with self.svc.uow:
            owner_id = next(iter(settings.trueconf_admins_id))

            conf_payload = ConferenceCreateIn(
                owner=owner_id,
                topic=conference_data.c_name,
                type=0,
                invitations=[{"id": owner_id}],
            )

            conf = await self.svc.conf_svc.create_conference(payload=conf_payload)

            conference_id = conf.id
            conference_name = conf.topic

            # 2) create users + add to conference (via invitations)
            for spec in conference_data.roles:
                if spec.count <= 0:
                    continue

                role_code = self._role_to_trueconf_role(spec.role)

                for i in range(1, spec.count + 1):
                    login = self._build_login(prefix=prefix, role=role_code, idx=i)
                
                password = generate_password(8)
                try:
                        user_payload = UserCreate(
                            login_name=login,
                            password=password,
                            email=self._build_email(login),
                            display_name=f"{role_code}-{i}",
                            groups=[],
                        )
                        user = await self.svc.user_svc.create_user(user_payload)
                        user_id = user.id
                except Exception as e:
                    raise RuntimeError(f"Create user failed: login={login} role={role_code}") from e

                try:
                    inv = await self.svc.inv_svc.add_user_to_conference(
                        conference_id,
                        user_id,
                    )
                except Exception as e:
                            raise RuntimeError(f"Add user to conf failed: conf_id={conference_id} user_id={user.id}") from e                

                link = getattr(inv, "link", None) or getattr(inv, "url", None) or None
                invite_link = f"{settings.trueconf_base_url}/c/{conference_id}"

                participants_out.append(
                    CreatedParticipant(
                        role=role_code,
                        user_id=user_id,
                        display_name=user.display_name,
                        invite_link=invite_link,
                        password=password,
                    )
                )

        return OrchestrationResult(
            conference_id=str(conference_id),
            conference_name=str(conference_name),
            participants=participants_out,
        )