from fastapi import APIRouter, Depends
from schemas.cost import CostIngestRequest
from services.ingest import ingest_cost
from api.deps import verify_api_key

router = APIRouter()


@router.post("/costs/ingest")
async def ingest(data: CostIngestRequest, _: str = Depends(verify_api_key)):
    return await ingest_cost(data)

@router.get("/costs/{campaign_id}")
async def get_costs(campaign_id: str, start_date: str = None, end_date: str = None, _: str = Depends(verify_api_key)):
    from database.connection import Database
    query = "SELECT * FROM campaign_costs WHERE campaign_id = $1"
    params = [campaign_id]
    
    from datetime import date
    if start_date:
        params.append(date.fromisoformat(start_date))
        query += f" AND date >= ${len(params)}"
    if end_date:
        params.append(date.fromisoformat(end_date))
        query += f" AND date <= ${len(params)}"
        
    query += " ORDER BY date DESC"
    
    async with Database.pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(row) for row in rows]
