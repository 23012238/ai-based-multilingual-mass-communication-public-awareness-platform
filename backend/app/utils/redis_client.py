import redis.asyncio as aioredis
from typing import Optional
from backend.app.config.settings import settings

class RedisClient:
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None

    async def init_redis(self):
        self.redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf8",
            decode_responses=True
        )

    async def get(self, key: str) -> Optional[str]:
        if self.redis:
            return await self.redis.get(key)
        return None

    async def set(self, key: str, value: str, expire: int = 3600):
        if self.redis:
            await self.redis.set(key, value, ex=expire)

    async def close(self):
        if self.redis:
            await self.redis.close()

redis_client = RedisClient()
