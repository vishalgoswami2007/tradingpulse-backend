# app/api/alerts.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.alert import Alert
from app.models.user import User
from app.schemas.alert import AlertResponse
from app.api.deps import get_current_user # <-- Import karo

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertResponse])
def get_alerts(
    outcome: Optional[str] = Query(None, description="Filter by WIN, LOSS, OPEN"),
    market: Optional[str] = Query(None, description="Filter by NSE or CRYPTO"),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Add kiya
):
    """Get alert history with filters for logged-in user"""
    # Sirf current user ke alerts fetch karo
    query = db.query(Alert).filter(Alert.user_id == current_user.id)

    if outcome:
        query = query.filter(Alert.outcome == outcome)
    if market:
        query = query.filter(Alert.market == market)

    alerts = query.order_by(Alert.triggered_at.desc()).limit(limit).all()
    return alerts


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(
    alert_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Add kiya
):
    """Get single alert details (only if it belongs to user)"""
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.user_id == current_user.id # Security check
    ).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert