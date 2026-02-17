from app.infrastructure.trueconf.client import TrueConfClient
from app.infrastructure.trueconf.gateways.base_gateway import TrueConfBaseGateway

class TrueConfUsersGateway(TrueConfBaseGateway):
    def __init__(self, tc: TrueConfClient):
        super().__init__(tc)

    async def create(self, payload: dict) -> dict:
        res = await self.tc.post("/api/v3.8/users", json=payload)
        return self._unwrap_obj(res, ctx="users.create", keys=("user",))

    async def edit(self, user_id: str, payload: dict) -> dict:
        res = await self.tc.put(f"/api/v3.8/users/{user_id}", json=payload)
        return self._unwrap_obj(res, ctx=f"users.edit({user_id})", keys=("user",))

    async def delete(self, user_id: str) -> dict:
        return await self.tc.delete(f"/api/v3.8/users/{user_id}")

    async def get(self, user_id: str, *, url_type: str = "dynamic") -> dict:
        res = await self.tc.get(f"/api/v3.8/users/{user_id}")
        return self._unwrap_obj(res, ctx=f"users.get({user_id})", keys=("user",))

    async def list(self) -> list[dict]:
        res = await self.tc.get("/api/v3.8/users")
        return self._unwrap_list(res, ctx="users.list", key="users")
