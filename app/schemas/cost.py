from pydantic import BaseModel, Field
from datetime import date


class CostIngestRequest(BaseModel):
    campaign_id: str = Field(..., max_length=64)
    network: str = Field(..., max_length=32)
    date: date
    spend: float
    impressions: int = 0
    clicks: int = 0
    conversions: int = 0
