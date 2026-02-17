from app.infrastructure.trueconf.gateways.users_gateway import TrueConfUsersGateway
from app.infrastructure.trueconf.groups_gateway import TrueConfGroupsGateway


class UserGroupSyncer:
    def __init__(self, users_tc: TrueConfUsersGateway, groups_tc: TrueConfGroupsGateway):
        self.users_tc = users_tc
        self.groups_tc = groups_tc

    async def get_current(self, user_id: str) -> set[str]:
        tc_user = await self.users_tc.get(user_id)
        groups = tc_user.get("groups") or []
        return {str(g["id"]) for g in groups if isinstance(g, dict) and "id" in g}

    async def sync(self, user_id: str, desired: set[str], *, remove_missing: bool) -> None:
        current = await self.get_current(user_id)
        to_add = desired - current
        to_remove = (current - desired) if remove_missing else set()

        for gid in sorted(to_add):
            await self.groups_tc.add_user_to_group(gid, user_id)

        for gid in sorted(to_remove):
            await self.groups_tc.remove_user_from_group(gid, user_id)
