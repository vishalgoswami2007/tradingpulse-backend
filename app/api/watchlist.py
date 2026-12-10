# app/api/watchlist.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.watchlist import Watchlist
from app.models.user import User
from app.api.deps import get_current_user # <-- Import

router = APIRouter(prefix="/api/watchlist", tags=["Watchlist"])


@router.post("", status_code=status.HTTP_201_CREATED)
def add_to_watchlist(
    symbol: str,
    market: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Use karo
):
    """Add asset to watchlist"""
    existing = db.query(Watchlist).filter(
        Watchlist.user_id == current_user.id,
        Watchlist.symbol == symbol,
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Asset already in watchlist")

    asset = Watchlist(
        user_id=current_user.id,
        symbol=symbol,
        market=market,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset


@router.get("")
def get_watchlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Use karo
):
    """Get user's watchlist"""
    assets = db.query(Watchlist).filter(Watchlist.user_id == current_user.id).all()
    return [
        {
            "id": a.id,
            "symbol": a.symbol,
            "market": a.market,
            "alerts_enabled": a.alerts_enabled,
        }
        for a in assets
    ]


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_watchlist(
    asset_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Use karo
):
    """Remove asset from watchlist"""
    asset = db.query(Watchlist).filter(
        Watchlist.id == asset_id,
        Watchlist.user_id == current_user.id # Security: Ensure user owns it
    ).first()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    db.delete(asset)
    db.commit()
    return None


@router.patch("/{asset_id}/toggle")
def toggle_alerts(
    asset_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Use karo
):
    """Toggle alerts for an asset"""
    asset = db.query(Watchlist).filter(
        Watchlist.id == asset_id,
        Watchlist.user_id == current_user.id
    ).first()
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    asset.alerts_enabled = not asset.alerts_enabled
    db.commit()
    db.refresh(asset)
    return {"id": asset.id, "alerts_enabled": asset.alerts_enabled}