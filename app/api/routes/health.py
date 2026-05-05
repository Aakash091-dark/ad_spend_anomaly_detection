from fastapi import APIRouter, Depends, Response
from database.connection import Database
from api.deps import verify_api_key

router = APIRouter()

@router.get("/health", dependencies=[Depends(verify_api_key)])
async def health_check(response: Response):
    status = {
        "status": "ok",
        "postgres": "disconnected",
        "redis": "disconnected"
    }

    try:
        if Database.pool:
            async with Database.pool.acquire() as conn:
                await conn.execute("SELECT 1")
            status["postgres"] = "ok"
    except Exception as e:
        status["postgres"] = f"error: {str(e)}"
        status["status"] = "error"

    try:
        if Database.redis_client:
            await Database.redis_client.ping()
            status["redis"] = "ok"
    except Exception as e:
        status["redis"] = f"error: {str(e)}"
        status["status"] = "error"
        
    if status["status"] == "error":
        response.status_code = 503
        
    return status
