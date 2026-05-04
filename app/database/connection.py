import asyncpg
import os
import redis.asyncio as redis

class Database:
    pool = None
    redis_client = None

    @classmethod
    async def connect(cls):
        if cls.pool is None:
            cls.pool = await asyncpg.create_pool(
                dsn=os.getenv("DATABASE_URL"),
                min_size=2,
                max_size=10
            )
            print("✅ Database connected")
        
        if cls.redis_client is None:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
            client = redis.from_url(redis_url, decode_responses=True)
            try:
                await client.ping()
                cls.redis_client = client
                print("✅ Redis connected")
            except Exception as e:
                print(f"⚠️ Redis connection failed: {e}. Running without cache.")
                cls.redis_client = None

    @classmethod
    async def disconnect(cls):
        if cls.pool:
            await cls.pool.close()
            print("❌ Database disconnected")
            
        if cls.redis_client:
            await cls.redis_client.aclose()
            print("❌ Redis disconnected")
