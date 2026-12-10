# app/services/market_data.py

import yfinance as yf
import ccxt
import pandas as pd
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


def fetch_stock_data(symbol: str, period: str = "5d", interval: str = "15m") -> Optional[pd.DataFrame]:
    """Fetch stock data from Yahoo Finance (NSE stocks)"""
    try:
        # NSE stocks ke liye ".NS" suffix lagana padta hai
        ticker_symbol = f"{symbol}.NS" if not symbol.endswith(".NS") else symbol
        ticker = yf.Ticker(ticker_symbol)
        df = ticker.history(period=period, interval=interval)
        
        if df.empty:
            logger.warning(f"No data found for {symbol}")
            return None
        
        # ✅ Column names ko lowercase me convert karo (FIX)
        df.columns = [col.lower() for col in df.columns]
        
        return df
    except Exception as e:
        logger.error(f"Error fetching stock data for {symbol}: {e}")
        return None


def fetch_crypto_data(symbol: str, timeframe: str = "15m", limit: int = 100) -> Optional[pd.DataFrame]:
    """Fetch crypto data from Bybit via CCXT"""
    try:
        exchange = ccxt.bybit()  # Binance ki jagah Bybit (India me aasaan)
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        
        if not ohlcv:
            logger.warning(f"No data found for {symbol}")
            return None
        
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        
        df.columns = [col.lower() for col in df.columns]
        
        return df
    except Exception as e:
        logger.error(f"Error fetching crypto data for {symbol}: {e}")
        return None


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> float:
    """Calculate RSI (Relative Strength Index)"""
    if len(df) < period + 1:
        return 50.0
    
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return round(float(rsi.iloc[-1]), 2)


def calculate_volume_spike(df: pd.DataFrame, period: int = 20) -> float:
    """Calculate volume spike (current volume / average volume)"""
    if len(df) < period + 1:
        return 1.0
    
    avg_volume = df['volume'].rolling(window=period).mean().iloc[-2]
    current_volume = df['volume'].iloc[-1]
    
    if avg_volume == 0:
        return 1.0
    
    return round(float(current_volume / avg_volume), 2)


def analyze_asset(symbol: str, market: str) -> Optional[Dict]:
    """Analyze a single asset and return metrics"""
    if market == "NSE":
        df = fetch_stock_data(symbol)
    else:
        df = fetch_crypto_data(symbol)
    
    if df is None or len(df) < 20:
        return None
    
    current_price = float(df['close'].iloc[-1])
    rsi = calculate_rsi(df)
    volume_spike = calculate_volume_spike(df)
    
    return {
        "symbol": symbol,
        "market": market,
        "price": current_price,
        "rsi": rsi,
        "volume_spike": volume_spike,
    }