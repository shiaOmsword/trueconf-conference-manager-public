from app.core.errors.service import ServiceError
from app.infrastructure.db.repositories.users.users_repo import UserRepository
from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway

from app.application.services.users.post_effects import UsersPostEffects
from app.application.services.users.projection_writer import UsersProjectionWriter
from app.core.utils.normalize import normalize_groups
from app.application.services.users.user_group_syncer import UserGroupSyncer
from app.infrastructure.db.repositories.users.users_schemas import UserOut, UserPatchIn
from app.core.utils.security import generate_password

"""
обновляемые / учитываемые поля через api
email
display_name
first_name
last_name
company
mobile_phone
work_phone
home_phone
is_active
"""
class UpdateUserUseCase:
    def __init__(
        self,
        *,
        repo: UserRepository,
        tc_users: TrueConfUsersGateway,
        writer: UsersProjectionWriter,
        effects: UsersPostEffects,
        syncer: UserGroupSyncer,
    ):
        self.repo = repo
        self.tc_users = tc_users
        self.writer = writer
        self.effects = effects
        self.syncer = syncer

    async def execute(self, user_id: str, payload: UserPatchIn) -> UserOut:
        payload_dict = payload.model_dump(exclude_none=True)
        try:
            raw_groups = payload_dict.pop("groups", None)
            desired_groups = normalize_groups(raw_groups)  # None => не трогаем

            print(payload_dict)
            tc_user = await self.tc_users.edit(user_id, payload_dict)
            tc_user = await self.tc_users.get(user_id)
        
            if desired_groups is not None:
                await self.syncer.sync(user_id, desired_groups, remove_missing=True)
                tc_user = await self.tc_users.get(user_id)
            try:
                await self.writer.upsert_one(tc_user)
            except Exception as e:
                error_msg = f"Error while editing user in DB {str(e)}"
                raise ServiceError(code="422", message=error_msg)
            
            await self.effects.user_changed(user_id)

            return UserOut(**tc_user)
        
        except Exception as e:
            error_msg = f"Error while editing user in {str(e)}"
            raise ServiceError(code="422", message=error_msg)
        
