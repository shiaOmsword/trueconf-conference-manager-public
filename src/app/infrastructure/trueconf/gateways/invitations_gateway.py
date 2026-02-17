from app.infrastructure.trueconf.client import TrueConfClient
from app.infrastructure.trueconf.gateways.base_gateway import TrueConfBaseGateway

class TrueConfInvitationsGateway(TrueConfBaseGateway):
    def __init__(self, tc: TrueConfClient):
        super().__init__(tc)
    
    async def create(self, *, conf_id:str, payload: dict) -> dict:
        res = await self.tc.post(f"/api/v3.8/conferences/{conf_id}/invitations", json=payload)
        return self._unwrap_obj(res, ctx="invitations.create", keys=("invitation",))
    
    async def get(self, *, conf_id:str, inv_id:str) -> dict:
        res = await self.tc.get(f"/api/v3.8/conferences/{conf_id}/invitations/{inv_id}")
        return self._unwrap_obj(res, ctx = "invitations.get", keys=("invitation",) )
    
    async def edit (self, *, conf_id:str, inv_id:str) -> dict:
        res = await self.tc.put(f"/api/v3.8/conferences/{conf_id}/invitations/{inv_id}")
        return self._unwrap_obj(res, ctx = "invitations.edit", keys=("invitation",) )
    
    async def delete (self, *, conf_id:str, inv_id:str) -> dict:
        return await self.tc.delete(f"/api/v3.8/conferences/{conf_id}/invitations/{inv_id}")
    
    async def list (self,*,  conf_id:str) -> list[dict]:
        res = await self.tc.get(f"/api/v3.8/conferences/{conf_id}/invitations")
        return self._unwrap_list(res, ctx="invitations.list" , key="invitations")
    