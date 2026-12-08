# app/api/alerts.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.alert import Alert
from app.models.user import User
from app.schemas.alert import AlertResponse

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertResponse])
def get_alerts(
    outcome: Optional[str] = Query(None, description="Filter by WIN, LOSS, OPEN"),
    market: Optional[str] = Query(None, description="Filter by NSE or CRYPTO"),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    """Get alert history with filters"""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    query = db.query(Alert).filter(Alert.user_id == user.id)

    if outcome:
        query = query.filter(Alert.outcome == outcome)
    if market:
        query = query.filter(Alert.market == market)

    alerts = query.order_by(Alert.triggered_at.desc()).limit(limit).all()
    return alerts


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    """Get single alert details"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert