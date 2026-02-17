# app/infrastructure/cache/freshness.py
from __future__ import annotations
import uuid
from redis.asyncio import Redis
import logging
log = logging.getLogger("freshness")

class FreshnessCache:
    def __init__(self, redis: Redis, *, prefix: str = "tc") -> None:
        self._r = redis
        self._prefix = prefix
        log.warning("FreshnessCache init prefix=%s redis=%s", self._prefix, id(self._r))

    def key_list(self, entity: str, *, scope: str = "list") -> str:
        key = f"{self._prefix}:{entity}:{scope}:fresh"
        log.warning("key_list(%s,%s) -> %s", entity, scope, key)
        return key

    def key_item(self, entity: str, entity_id: str) -> str:
        return f"{self._prefix}:{entity}:item:{entity_id}:fresh"

    def key_lock_list(self, entity: str, *, scope: str = "list") -> str:
        return f"{self._prefix}:{entity}:{scope}:lock"

    def key_lock_item(self, entity: str, entity_id: str) -> str:
        return f"{self._prefix}:{entity}:item:{entity_id}:lock"

    async def is_fresh(self, key: str) -> bool:
        return bool(await self._r.exists(key))

    async def mark_fresh(self, key: str, ttl_seconds: int) -> None:
        await self._r.set(key, "1", ex=ttl_seconds)

    async def invalidate(self, key: str) -> None:
        await self._r.delete(key)

    async def try_lock(self, key: str, ttl_seconds: int = 10) -> str | None:
        token = str(uuid.uuid4())
        ok = await self._r.set(key, token, nx=True, ex=ttl_seconds)
        return token if ok else None

    async def unlock(self, key: str, token: str) -> None:
        val = await self._r.get(key)
        if val is None:
            return
        if isinstance(val, bytes):
            val = val.decode()
        if val == token:
            await self._r.delete(key)
