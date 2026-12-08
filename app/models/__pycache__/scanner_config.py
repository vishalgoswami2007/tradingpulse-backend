# app/models/scanner_config.py

from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base


class ScannerConfig(Base):
    __tablename__ = "scanner_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True, index=True)
    
    # Filters
    min_rsi = Column(Float, default=60.0)
    min_volume = Column(Float, default=2.0)
    timeframe = Column(String, default="15m")
    market_filter = Column(String, default="ALL")  # ALL, NSE, CRYPTO
    breakouts_only = Column(Boolean, default=False)
    
    # Telegram
    telegram_chat_id = Column(String, nullable=True)
    telegram_enabled = Column(Boolean, default=False)
    
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())