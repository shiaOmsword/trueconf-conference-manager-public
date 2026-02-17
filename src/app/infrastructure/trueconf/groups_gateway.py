# app/infrastructure/trueconf/groups_gateway.py
from app.infrastructure.trueconf.client import TrueConfClient
from app.infrastructure.trueconf.gateways.base_gateway import TrueConfBaseGateway
class TrueConfGroupsGateway(TrueConfBaseGateway):
    def __init__(self, tc: TrueConfClient):
        super().__init__(tc)

    async def create(self, payload: dict) -> dict:
        res = await self.tc.post("/api/v3.8/groups", json=payload)
        return self._unwrap_obj(res, ctx="groups.create", keys=("group",))

    async def get(self, group_id: str) -> dict:
        res = await self.tc.get(f"/api/v3.8/groups/{group_id}")
        return self._unwrap_obj(res, ctx=f"groups.get({group_id})", keys=("group",))

    async def edit(self, group_id: str, payload: dict) -> dict:
        res = await self.tc.put(f"/api/v3.8/groups/{group_id}", json=payload)
        return self._unwrap_obj(res, ctx=f"groups.edit({group_id})", keys=("group",))

    async def delete(self, group_id: str) -> dict:
        return await self.tc.delete(f"/api/v3.8/groups/{group_id}")

    async def list(self) -> list[dict]:
        res = await self.tc.get("/api/v3.8/groups")
        return self._unwrap_list(res, ctx="groups.list", key="groups")

    async def add_user_to_group(self, group_id: str, user_id: str) -> dict:
        return await self.tc.post(
            f"/api/v3.8/groups/{group_id}/users",
            json={"user_id": user_id},
        )

    async def remove_user_from_group(self, group_id: str, user_id: str) -> dict:
        return await self.tc.delete(f"/api/v3.8/groups/{group_id}/users/{user_id}")