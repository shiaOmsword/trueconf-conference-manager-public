from app.infrastructure.cache.freshness import FreshnessCache
from redis import Redis
class UsersPostEffects:
    def __init__(self, freshness: FreshnessCache, redis: Redis, ttl_item: int, ttl_list: int):
        self.freshness = freshness
        self.redis = redis
        self.ttl_item = ttl_item
        self.ttl_list = ttl_list

    async def user_changed(self, user_id: str) -> None:
        await self.freshness.invalidate(self.freshness.key_list("users"))
        await self.freshness.mark_fresh(self.freshness.key_item("users", user_id), self.ttl_item)
        await self.redis.publish("events:users", "updated")

    async def user_deleted(self, user_id: str) -> None:
        await self.freshness.invalidate(self.freshness.key_item("users", user_id))
        await self.redis.publish("events:users", "updated")
