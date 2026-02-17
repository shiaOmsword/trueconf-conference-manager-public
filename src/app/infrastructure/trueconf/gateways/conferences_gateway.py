from app.infrastructure.trueconf.client import TrueConfClient
from app.infrastructure.trueconf.gateways.base_gateway import TrueConfBaseGateway

class TrueConfConferencesGateway(TrueConfBaseGateway):
    def __init__(self, tc: TrueConfClient):
        super().__init__(tc)

    async def create(self, payload: dict) -> dict:
        #print(f"Sending to TrueConf API: {payload}")
        res = await self.tc.post("/api/v3.8/conferences", json=payload)
        #print(f"Response from TrueConf: {res}")
        return self._unwrap_obj(res, ctx="conferences.create", keys=("conference",))

    async def get(self, conference_id: str) -> dict:
        res = await self.tc.get(f"/api/v3.8/conferences/{conference_id}")
        return self._unwrap_obj(res, ctx=f"conferences.get({conference_id})", keys=("conference",))

    async def edit(self, conference_id: str, payload: dict) -> dict:
        res = await self.tc.put(f"/api/v3.8/conferences/{conference_id}", json=payload)
        return self._unwrap_obj(res, ctx=f"conferences.edit({conference_id})", keys=("conference",))

    async def delete(self, conference_id: str) -> dict:
        return await self.tc.delete(f"/api/v3.8/conferences/{conference_id}")

    async def list(self) -> list[dict]:
        res = await self.tc.get("/api/v3.8/conferences")
        return self._unwrap_list(res, ctx="conferences.list", key="conferences")