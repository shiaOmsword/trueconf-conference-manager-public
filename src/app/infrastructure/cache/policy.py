# app/infrastructure/cache/policy.py
from __future__ import annotations
from typing import Awaitable, Callable, TypeVar

from app.infrastructure.cache.freshness import FreshnessCache

T = TypeVar("T")

class CachePolicy:
    def __init__(self, freshness: FreshnessCache, *, lock_ttl: int = 10) -> None:
        self.freshness = freshness
        self.lock_ttl = lock_ttl

    async def cached_item(
        self,
        *,
        entity: str,
        entity_id: str,
        ttl: int,
        from_db: Callable[[], Awaitable[T]],
        refresh: Callable[[], Awaitable[T]],
    ) -> T:
        fresh_key = self.freshness.key_item(entity, entity_id)
        lock_key = self.freshness.key_lock_item(entity, entity_id)

        if await self.freshness.is_fresh(fresh_key):
            return await from_db()

        token = await self.freshness.try_lock(lock_key, ttl_seconds=self.lock_ttl)
        if not token:
            # кто-то уже обновляет: отдаём из БД "как есть"
            return await from_db()

        try:
            value = await refresh()
            await self.freshness.mark_fresh(fresh_key, ttl_seconds=ttl)
            return value
        finally:
            await self.freshness.unlock(lock_key, token)

    async def cached_list(
        self,
        *,
        entity: str,
        ttl: int,
        from_db: Callable[[], Awaitable[T]],
        refresh: Callable[[], Awaitable[T]],
        scope: str = "list",
    ) -> T:
        fresh_key = self.freshness.key_list(entity, scope=scope)
        lock_key = self.freshness.key_lock_list(entity, scope=scope)

        if await self.freshness.is_fresh(fresh_key):
            return await from_db()

        token = await self.freshness.try_lock(lock_key, ttl_seconds=self.lock_ttl)
        if not token:
            return await from_db()

        try:
            value = await refresh()
            await self.freshness.mark_fresh(fresh_key, ttl_seconds=ttl)
            return value
        finally:
            await self.freshness.unlock(lock_key, token)
