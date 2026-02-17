from app.infrastructure.cache.freshness import FreshnessCache
from redis import Redis

class InvitationsPostEffects:
    def __init__(self, freshness: FreshnessCache, redis: Redis, ttl_item: int, ttl_list: int):
        self.freshness = freshness
        self.redis = redis
        self.ttl_item = ttl_item
        self.ttl_list = ttl_list
    
    async def invitation_changed(self, c_id:str)-> None:
        await self.freshness.invalidate(self.freshness.key_list("invitations"))
        await self.freshness.mark_fresh(self.freshness.key_item("invitations", c_id), self.ttl_item)
        await self.redis.publish("events:invitations", "updated")
    
    async def invitation_deleted(self, c_id: str) -> None:
        await self.freshness.invalidate(self.freshness.key_item("invitations", c_id))
        await self.redis.publish("events:invitations", "updated")