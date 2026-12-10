# app/test_scan.py

from app.services.scanner_engine import scan_all_watchlists
from app.services.market_data import analyze_asset
from app.core.database import SessionLocal
from app.models.scanner_config import ScannerConfig
from app.models.watchlist import Watchlist
from app.models.user import User

if __name__ == "__main__":
    db = SessionLocal()
    try:
        user = db.query(User).first()
        if not user:
            print("❌ No user found!")
            exit()

        print(f"✅ Found user: {user.email} (ID: {user.id})")

        # Config setup
        config = db.query(ScannerConfig).filter(ScannerConfig.user_id == user.id).first()
        if not config:
            config = ScannerConfig(user_id=user.id)
            db.add(config)

        config.telegram_chat_id = "8086983170" # <-- TERA CHAT ID (sahi hai?)
        config.telegram_enabled = True
        config.min_rsi = 40.0
        config.min_volume = 0.5
        db.commit()
        print("✅ Scanner config updated (RSI > 40, Vol > 0.5)")

        # Default assets (TATAMOTORS ko TCS kiya)
        default_assets = [
            {"symbol": "RELIANCE", "market": "NSE"},
            {"symbol": "INFY", "market": "NSE"},
            {"symbol": "TCS", "market": "NSE"},
            {"symbol": "BTC/USDT", "market": "CRYPTO"},
            {"symbol": "SOL/USDT", "market": "CRYPTO"},
        ]
        
        for asset in default_assets:
            existing = db.query(Watchlist).filter(
                Watchlist.user_id == user.id, 
                Watchlist.symbol == asset["symbol"]
            ).first()
            if not existing:
                db.add(Watchlist(user_id=user.id, symbol=asset["symbol"], market=asset["market"]))
        db.commit()

        # Debug check
        print("\n🔍 Debugging Asset Metrics:")
        for asset in default_assets:
            metrics = analyze_asset(asset["symbol"], asset["market"])
            if metrics:
                print(f"-> {asset['symbol']} ({asset['market']}): Price={metrics['price']}, RSI={metrics['rsi']}, VolSpike={metrics['volume_spike']}x")
            else:
                print(f"-> {asset['symbol']}: Failed.")

        # Run scan
        print("\n🚀 Starting manual scan...\n")
        scan_all_watchlists()
        print("\n🏁 Scan complete! Check your Telegram.\n")

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()