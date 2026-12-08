# app/schemas/scanner.py

from pydantic import BaseModel
from typing import Optional


class ScannerConfigUpdate(BaseModel):
    min_rsi: Optional[float] = None
    min_volume: Optional[float] = None
    timeframe: Optional[str] = None
    market_filter: Optional[str] = None
    breakouts_only: Optional[bool] = None


class ScannerConfigResponse(BaseModel):
    id: int
    user_id: int
    min_rsi: float
    min_volume: float
    timeframe: str
    market_filter: str
    breakouts_only: bool
    telegram_chat_id: Optional[str] = None
    telegram_enabled: bool

    class Config:
        from_attributes = True