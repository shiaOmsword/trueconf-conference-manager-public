# app/api/routes/events.py
import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Callable

from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse

from app.api.deps import get_redis

router = APIRouter(prefix="/events", tags=["events"])


@dataclass(frozen=True)
class SseTopic:
    """
    topic описывает:
    - redis_channel: куда подписываемся
    - event_name: имя SSE события (то, что слушает фронт: groups_changed/users_changed/...)
    """
    redis_channel: str
    event_name: str


class RedisSseStream:
    def __init__(self, *, redis, topic: SseTopic):
        self.redis = redis
        self.topic = topic

    async def __call__(self) -> EventSourceResponse:
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(self.topic.redis_channel)

        async def gen() -> AsyncIterator[dict]:
            try:
                while True:
                    msg = await pubsub.get_message(
                        ignore_subscribe_messages=True,
                        timeout=1.0,
                    )

                    if msg and msg.get("type") == "message":
                        data = msg.get("data")
                        if isinstance(data, (bytes, bytearray)):
                            data = data.decode("utf-8", errors="ignore")

                        # data лучше держать небольшим: "updated" / json / etc.
                        yield {"event": self.topic.event_name, "data": data}
                    else:
                        yield {"event": "ping", "data": "1"}

                    await asyncio.sleep(0.5)
            finally:
                await pubsub.unsubscribe(self.topic.redis_channel)
                await pubsub.close()

        return EventSourceResponse(gen())


def sse_endpoint(topic: SseTopic) -> Callable:
    """
    Фабрика FastAPI-эндпоинта под конкретный topic.
    """
    async def endpoint(redis=Depends(get_redis)):
        return await RedisSseStream(redis=redis, topic=topic)()
    return endpoint


# --- Доменные SSE endpoints (добавляешь новые одной строкой) ---

router.add_api_route(
    "/groups",
    sse_endpoint(SseTopic(redis_channel="events:groups", event_name="groups_changed")),
    methods=["GET"],
)

router.add_api_route(
    "/users",
    sse_endpoint(SseTopic(redis_channel="events:users", event_name="users_changed")),
    methods=["GET"],
)


router.add_api_route(
    "/conferences",
    sse_endpoint(SseTopic(redis_channel="events:conferences", event_name="conferences_changed")),
    methods=["GET"],
)
