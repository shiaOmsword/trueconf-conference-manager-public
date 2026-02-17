
from app.infrastructure.db.repositories.groups.schemas_groups import GroupPatchIn, GroupOut


from app.infrastructure.db.uow import UnitOfWork
from app.infrastructure.db.repositories.groups.groups_repo import GroupRepository
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway
from app.application.services.groups.post_effects import GroupsPostEffects
from app.application.services.groups.projection_writer import GroupsProjectionWriter

class DeleteGroupUseCase:
    def __init__(
        self,
        *,
        uow: UnitOfWork,
        tc_groups: TrueConfGroupsGateway,
        repo: GroupRepository,
        effects: GroupsPostEffects,
        groups_projection: GroupsProjectionWriter,
    ):
        self.uow = uow
        self.tc_groups = tc_groups
        self.repo = repo
        self.effects = effects
        self.groups_projection = groups_projection
    async def execute(self, group_id: str) -> dict:
         res = await self.tc_groups.delete(group_id)

         await self.groups_projection.delete_one(group_id)
         await self.effects.group_changed(group_id)
         
         return res
