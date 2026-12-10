# app/services/scanner_engine.py

from sqlalchemy.orm import Session
from typing import List, Dict
import logging
from app.core.database import SessionLocal
from app.models.watchlist import Watchlist
from app.models.alert import Alert
from app.models.scanner_config import ScannerConfig
from app.services.market_data import analyze_asset
from app.services.telegram_bot import send_telegram_alert, format_breakout_message # <-- Import

logger = logging.getLogger(__name__)


def scan_all_watchlists():
    """Scan all users' watchlists and generate alerts"""
    db = SessionLocal()
    try:
        watchlist_assets = db.query(Watchlist).filter(Watchlist.alerts_enabled == True).all()
        
        if not watchlist_assets:
            logger.info("No active watchlist assets to scan")
            return
        
        logger.info(f"Scanning {len(watchlist_assets)} assets...")
        
        for asset in watchlist_assets:
            try:
                metrics = analyze_asset(asset.symbol, asset.market)
                if not metrics:
                    continue
                
                config = db.query(ScannerConfig).filter(
                    ScannerConfig.user_id == asset.user_id
                ).first()
                
                min_rsi = config.min_rsi if config else 60.0
                min_volume = config.min_volume if config else 2.0
                
                # Check breakout condition
                if metrics['rsi'] >= min_rsi and metrics['volume_spike'] >= min_volume:
                    strategy_name = f"RSI({min_rsi}) + Volume({min_volume}x) Breakout"
                    
                    alert = Alert(
                        user_id=asset.user_id,
                        symbol=metrics['symbol'],
                        market=metrics['market'],
                        strategy=strategy_name,
                        trigger_price=str(metrics['price']),
                        rsi=metrics['rsi'],
                        volume_spike=metrics['volume_spike'],
                        outcome="OPEN",
                    )
                    db.add(alert)
                    db.commit()
                    db.refresh(alert)
                    
                    logger.info(f"🚨 BREAKOUT: {metrics['symbol']} | RSI: {metrics['rsi']} | Vol: {metrics['volume_spike']}x")
                    
                    # Send Telegram alert
                    if config and config.telegram_enabled and config.telegram_chat_id:
                        message = format_breakout_message(
                            symbol=metrics['symbol'],
                            market=metrics['market'],
                            price=metrics['price'],
                            rsi=metrics['rsi'],
                            volume_spike=metrics['volume_spike'],
                            strategy=strategy_name,
                        )
                        success = send_telegram_alert(config.telegram_chat_id, message)
                        
                        if success:
                            alert.telegram_sent = True
                            db.commit()
                    
            except Exception as e:
                logger.error(f"Error scanning {asset.symbol}: {e}")
                continue
    
    finally:
        db.close()