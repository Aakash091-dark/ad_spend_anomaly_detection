from fastapi import APIRouter
from database.connection import Database

router = APIRouter()

@router.get("/health")
async def health_check():
    status = {
        "status": "ok",
        "postgres": "disconnected",
        "redis": "disconnected"
    }
    
    # Check Postgres
    try:
        if Database.pool:
            async with Database.pool.acquire() as conn:
                await conn.execute("SELECT 1")
            status["postgres"] = "ok"
    except Exception as e:
        status["postgres"] = f"error: {str(e)}"
        status["status"] = "error"
        
    # Check Redis
    try:
        if Database.redis_client:
            await Database.redis_client.ping()
            status["redis"] = "ok"
    except Exception as e:
        status["redis"] = f"error: {str(e)}"
        status["status"] = "error"
        
    return status
