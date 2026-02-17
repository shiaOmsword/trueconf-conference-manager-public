from __future__ import annotations

import httpx

from app.core.config import settings
from app.domain.models import TokenRecord


class TrueConfOAuthFetcher:
    def __init__(self) -> None:
        self._token_url = settings.trueconf_oauth_token_url

    async def fetch(self) -> TokenRecord:
        async with httpx.AsyncClient(
            timeout=settings.http_timeout_s,
            verify=settings.trueconf_ca_bundle if settings.trueconf_verify_ssl else False,
        ) as client:
            resp = await client.post(
                self._token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": settings.trueconf_client_id,
                    "client_secret": settings.trueconf_client_secret,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            if resp.status_code != 200:
                raise RuntimeError(
                    f"OAuth token fetch failed: {resp.status_code} "
                    f"content-type={resp.headers.get('content-type')} "
                    f"body={resp.text[:500]}"
                )          
            # даже при 200 может быть не json:
            ct = resp.headers.get("content-type", "")
            if "application/json" not in ct:
                raise RuntimeError(
                    f"OAuth token fetch returned non-JSON: "
                    f"{resp.status_code} content-type={ct} body={resp.text[:500]}"
                )                  
            resp.raise_for_status()
            data = resp.json()

        return TokenRecord.from_oauth_response(data)
