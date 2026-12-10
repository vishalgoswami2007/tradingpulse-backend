# app/services/scanner_engine.py

from sqlalchemy.orm import Session
from typing import List, Dict
import logging
from app.core.database import SessionLocal
from app.models.watchlist import Watchlist
from app.models.alert import Alert
from app.models.scanner_config import ScannerConfig
from app.services.market_data import analyze_asset

logger = logging.getLogger(__name__)


def scan_all_watchlists():
    """Scan all users' watchlists and generate alerts"""
    db = SessionLocal()
    try:
        # Get all active watchlist assets
        watchlist_assets = db.query(Watchlist).filter(Watchlist.alerts_enabled == True).all()
        
        if not watchlist_assets:
            logger.info("No active watchlist assets to scan")
            return
        
        logger.info(f"Scanning {len(watchlist_assets)} assets...")
        
        for asset in watchlist_assets:
            try:
                # Analyze asset
                metrics = analyze_asset(asset.symbol, asset.market)
                if not metrics:
                    continue
                
                # Get user's scanner config
                config = db.query(ScannerConfig).filter(
                    ScannerConfig.user_id == asset.user_id
                ).first()
                
                # Default thresholds if no config
                min_rsi = config.min_rsi if config else 60.0
                min_volume = config.min_volume if config else 2.0
                
                # Check breakout condition
                if metrics['rsi'] >= min_rsi and metrics['volume_spike'] >= min_volume:
                    # Create alert
                    alert = Alert(
                        user_id=asset.user_id,
                        symbol=metrics['symbol'],
                        market=metrics['market'],
                        strategy=f"RSI({min_rsi}) + Volume({min_volume}x) Breakout",
                        trigger_price=str(metrics['price']),
                        rsi=metrics['rsi'],
                        volume_spike=metrics['volume_spike'],
                        outcome="OPEN",
                    )
                    db.add(alert)
                    db.commit()
                    
                    logger.info(f"🚨 BREAKOUT: {metrics['symbol']} | RSI: {metrics['rsi']} | Vol: {metrics['volume_spike']}x")
                    
                    # TODO: Send Telegram alert
                    
            except Exception as e:
                logger.error(f"Error scanning {asset.symbol}: {e}")
                continue
    
    finally:
        db.close()