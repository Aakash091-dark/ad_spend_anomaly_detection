from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional
import json
from api.deps import verify_api_key
from database.connection import Database

router = APIRouter()

@router.get("/anomalies")
async def get_anomalies(
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    _: str = Depends(verify_api_key)
):
    cache_key = f"anomalies:{severity}:{acknowledged}:{limit}:{offset}"
    
    if Database.redis_client:
        cached_data = await Database.redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

    query = "SELECT * FROM cost_anomalies WHERE 1=1"
    params = []
    
    if severity:
        params.append(severity)
        query += f" AND severity = ${len(params)}"
    if acknowledged is not None:
        params.append(acknowledged)
        query += f" AND acknowledged = ${len(params)}"
        
    query += f" ORDER BY detected_at DESC LIMIT {limit} OFFSET {offset}"
    
    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        result = []
        for row in rows:
            row_dict = dict(row)
            # convert datetime to string
            if 'detected_at' in row_dict and row_dict['detected_at']:
                row_dict['detected_at'] = row_dict['detected_at'].isoformat()
            if 'details' in row_dict and isinstance(row_dict['details'], str):
                row_dict['details'] = json.loads(row_dict['details'])
            result.append(row_dict)
            
        if Database.redis_client:
            await Database.redis_client.setex(cache_key, 60, json.dumps(result))
            
        return result

@router.patch("/anomalies/{id}/acknowledge")
async def acknowledge_anomaly(id: int, _: str = Depends(verify_api_key)):
    async with Database.pool.acquire() as conn:
        result = await conn.execute(
            "UPDATE cost_anomalies SET acknowledged = TRUE WHERE id = $1", id
        )
        if result == "UPDATE 0":
            raise HTTPException(status_code=404, detail="Anomaly not found")
            
    if Database.redis_client:
        # Simple cache invalidation: delete all anomaly caches
        keys = await Database.redis_client.keys("anomalies:*")
        if keys:
            await Database.redis_client.delete(*keys)
            
    return {"message": "Anomaly acknowledged successfully"}
