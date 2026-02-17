
from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.application.services.groups.post_effects import GroupsPostEffects
from app.application.services.groups.projection_writer import GroupsProjectionWriter
from app.infrastructure.db.repositories.groups.schemas_groups import GroupCreate, GroupOut

from app.core.utils.normalize import clear_optional_str_field, clean_optional_str_list_field
class CreateGroupUseCase:
    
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
    
    async def execute(self, payload:GroupCreate) -> GroupOut:
        data = payload.model_dump(exclude_none=True)
        clear_optional_str_field(data, "display_name")
        clean_optional_str_list_field(data,"rights")
                
        if data.get("allowed_webtools") == []:
            data.pop("allowed_webtools", None)
            
        tc_created = await self.tc_groups.create(data)
        group_id = tc_created["id"]

        await self.groups_projection.upsert_one(tc_created)
        await self.effects.group_changed(group_id)
        
        return GroupOut(**tc_created)

