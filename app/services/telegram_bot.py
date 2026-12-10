# app/services/telegram_bot.py

import requests
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


def send_telegram_alert(chat_id: str, message: str) -> bool:
    """Send a message to a Telegram chat using Bot API"""
    if not settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_BOT_TOKEN == "placeholder":
        logger.warning("Telegram Bot Token not configured")
        return False

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": chat_id,
        "text": message,
        "disable_web_page_preview": True,
        # "parse_mode": "Markdown",  <-- Hata diya
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        logger.info(f"Telegram alert sent to {chat_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to send Telegram alert: {e}")
        return False


def format_breakout_message(
    symbol: str,
    market: str,
    price: float,
    rsi: float,
    volume_spike: float,
    strategy: str,
) -> str:
    """Format a professional breakout alert message"""
    emoji = "🚨"
    market_flag = "🇮🇳" if market == "NSE" else "🌐"
    
    message = f"""
{emoji} BREAKOUT DETECTED {emoji}

{market_flag} Asset: {symbol}
💰 Price: ${price:,.2f}
📊 RSI (14): {rsi}
📈 Volume Spike: {volume_spike}x
🎯 Strategy: {strategy}

⏰ Time: Just Now
🔗 Chart: https://tradingview.com

TradingPulse • Institutional Scanner
    """
    return message.strip()