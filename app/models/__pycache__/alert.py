# app/models/alert.py

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Asset info
    symbol = Column(String, nullable=False, index=True)
    market = Column(String, nullable=False)  # NSE, CRYPTO
    strategy = Column(String, nullable=False)
    timeframe = Column(String, default="15m")
    
    # Trigger details
    trigger_price = Column(String, nullable=False)
    peak_price = Column(String, nullable=True)
    gain_percent = Column(Float, default=0.0)
    
    # Indicators at trigger
    rsi = Column(Float, nullable=False)
    volume_spike = Column(Float, nullable=False)
    
    # Outcome: WIN, LOSS, OPEN
    outcome = Column(String, default="OPEN", index=True)
    
    # Delivery
    latency_ms = Column(Integer, default=0)
    telegram_sent = Column(Boolean, default=False)
    
    # Timestamps
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())