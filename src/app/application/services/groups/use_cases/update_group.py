
from app.infrastructure.db.repositories.groups.schemas_groups import GroupPatchIn, GroupOut


from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.application.services.groups.post_effects import GroupsPostEffects
from app.application.services.groups.projection_writer import GroupsProjectionWriter

from app.core.utils.normalize import send_or_remove_key, clean_optional_str_list_field

class UpdateGroupUseCase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        repo:GroupRepository,
        tc_groups:TrueConfGroupsGateway,
        groups_projection:GroupsProjectionWriter,
        effects:GroupsPostEffects,
    ):
        self.uow = uow
        self.repo = repo
        self.tc_groups = tc_groups
        self.effects = effects
        self.groups_projection = groups_projection
    
    async def execute(self, group_id: str, payload: GroupPatchIn) -> GroupOut:
        data = payload.model_dump(exclude_none=True)
        display_name_current = await self.repo.get_display_name(group_id)
        
        send_or_remove_key(data, "display_name", current_value=display_name_current)
        clean_optional_str_list_field(data,"rights")
        
        tc_group = await self.tc_groups.edit(group_id, data)
        tc_group = await self.tc_groups.get(group_id)
        
        await self.groups_projection.upsert_one(tc_group)
        await self.effects.group_changed(group_id)
        return GroupOut(**tc_group)