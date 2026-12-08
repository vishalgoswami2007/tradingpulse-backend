# app/schemas/alert.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AlertResponse(BaseModel):
    id: int
    user_id: int
    symbol: str
    market: str
    strategy: str
    timeframe: str
    trigger_price: str
    peak_price: Optional[str] = None
    gain_percent: float
    rsi: float
    volume_spike: float
    outcome: str
    latency_ms: int
    telegram_sent: bool
    triggered_at: datetime

    class Config:
        from_attributes = True