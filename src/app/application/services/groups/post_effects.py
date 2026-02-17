from app.infrastructure.cache.freshness import FreshnessCache
from redis import Redis

class GroupsPostEffects:
    def __init__(self, freshness: FreshnessCache, redis: Redis, ttl_item: int, ttl_list: int):
        self.freshness = freshness
        self.redis = redis
        self.ttl_item = ttl_item
        self.ttl_list = ttl_list

    async def group_changed(self, group_id: str) -> None:
        await self.freshness.invalidate(self.freshness.key_list("groups"))
        await self.freshness.mark_fresh(self.freshness.key_item("groups", group_id), self.ttl_item)
        await self.redis.publish("events:groups", "updated")

    async def group_deleted(self, group_id: str) -> None:
        await self.freshness.invalidate(self.freshness.key_item("groups", group_id))
        await self.redis.publish("events:groups", "updated")
