from logging import Logger
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.application.services.users.user_group_syncer import UserGroupSyncer
from app.application.services.users.post_effects import UsersPostEffects
from app.core.utils.normalize import normalize_groups

from app.infrastructure.db.repositories.users.users_schemas import UserCreate, UserOut
from app.core.utils.security import generate_password
class CreateUserUseCase:
    def __init__(
        self,
        *,
        logger: Logger,
        uow: UnitOfWork,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        syncer: UserGroupSyncer,
        effects: UsersPostEffects,
    ):
        self.logger = logger
        self.uow = uow
        self.repo = repo
        self.tc_users = tc_users
        self.syncer = syncer
        self.effects = effects

    async def execute(self, payload: UserCreate) -> UserOut:
        # ВАЖНО: валидацию ты сам хочешь делать снаружи сервиса — ок.
        payload_dict = payload.model_dump(exclude_none=True)
        row = generate_password(8)
        payload_dict["password"] = row
        
        raw_groups = payload_dict.pop("groups", None)
        desired_groups = normalize_groups(raw_groups)
        desired_groups = desired_groups or set()  # create: None => set()

        self.logger.info("Create user started", extra={"login_name": payload.login_name})

        tc_created = await self.tc_users.create(payload_dict)
        user_id = tc_created["id"]

        await self.syncer.sync(user_id, desired_groups, remove_missing=False)

        tc_user = await self.tc_users.get(user_id)

        async with self.uow:
            await self.repo.upsert_from_trueconf(self.repo.tc_mapper, tc_user)
            await self.uow.commit()

        await self.effects.user_changed(user_id)

        self.logger.info("Create user finished", extra={"user_id": user_id})
        return UserOut(**tc_user)
