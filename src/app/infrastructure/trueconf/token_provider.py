from __future__ import annotations

import asyncio
import uuid
from typing import Optional

from redis.asyncio import Redis

from app.core.config import settings
from app.domain.models import TokenRecord
from .oauth_fetcher import TrueConfOAuthFetcher
from .token_store import RedisTokenStore


class TrueConfTokenProvider:
    def __init__(
        self,
        *,
        redis: Redis,
        store: Optional[RedisTokenStore] = None,
        fetcher: Optional[TrueConfOAuthFetcher] = None,
    ) -> None:
        self._redis = redis
        self._store = store or RedisTokenStore(redis, cache_key=settings.trueconf_token_cache_key)
        self._fetcher = fetcher or TrueConfOAuthFetcher()

        self._lock_key = settings.trueconf_token_lock_key

    async def get_token(self) -> str:
        token = await self._store.get()
        if token and not token.is_expiring_soon(threshold_seconds=60):
            return token.access_token

        # нет токена или скоро истечёт — обновляем (желательно одним воркером)
        await self._refresh_with_lock()

        token2 = await self._store.get()
        if not token2:
            # на случай совсем жёсткого фейла
            token2 = await self._fetcher.fetch()
            await self._store.set(token2)

        return token2.access_token

    async def _refresh_with_lock(self) -> None:
        lock_value = uuid.uuid4().hex

        # simple Redis lock: SET key value NX EX
        got = await self._redis.set(self._lock_key, lock_value, nx=True, ex=10)
        if got:
            try:
                fresh = await self._fetcher.fetch()
                await self._store.set(fresh)
            finally:
                # освобождаем только свой lock
                current = await self._redis.get(self._lock_key)
                if isinstance(current, (bytes, bytearray)):
                    current = current.decode("utf-8", errors="ignore")
                if current == lock_value:
                    await self._redis.delete(self._lock_key)
            return

        # кто-то уже обновляет — чуть ждём и выходим
        for _ in range(10):
            await asyncio.sleep(0.2)
            token = await self._store.get()
            if token and not token.is_expired():
                return
