# app/infrastructure/trueconf/client.py
from __future__ import annotations
import httpx

from .token_provider import TrueConfTokenProvider
from app.core.errors.trueconf import TrueConfAuthError, TrueConfUpstreamError
class TrueConfClient:
    def __init__(self, token_provider: TrueConfTokenProvider, http: httpx.AsyncClient) -> None:
        self._token_provider = token_provider
        self._http = http

    async def request(self, method: str, path: str, *, json: dict | None = None) -> dict:
        try:
            token = await self._token_provider.get_token()
        except TrueConfAuthError:
            raise TrueConfAuthError("Failed to retrieve token")
        try:
            resp = await self._http.request(
                method,
                path,
                headers={"Authorization": f"Bearer {token}"},
                json=json,
            )
        except httpx.TimeoutException as e:
            raise TrueConfUpstreamError(status=504, body="timeout", cause=e)
        
        if resp.status_code in (401, 403):
            raise TrueConfAuthError(details={"status": resp.status_code, "body": resp.text})

        #if resp.status_code >= 400:
            #raise TrueConfUpstreamError(status=resp.status_code, body=resp.text)
        ct = resp.headers.get("content-type", "")
        if "application/json" not in ct:
            raise TrueConfUpstreamError(status=resp.status_code, body=resp.text)
        return resp.json()

    async def get(self, path: str) -> dict:
        return await self.request("GET", path)

    async def post(self, path: str, *, json: dict) -> dict:
        return await self.request("POST", path, json=json)

    async def put(self, path: str, *, json: dict) -> dict:
        return await self.request("PUT", path, json=json)

    async def patch(self, path: str, *, json: dict) -> dict:
        return await self.request("PATCH", path, json=json)
    
    async def delete(self, path: str,) -> dict:
        return await self.request("DELETE", path)
