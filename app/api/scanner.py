# app/api/scanner.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.scanner_config import ScannerConfig
from app.models.user import User
from app.schemas.scanner import ScannerConfigUpdate, ScannerConfigResponse

router = APIRouter(prefix="/api/scanner", tags=["Scanner"])


@router.get("/config", response_model=ScannerConfigResponse)
def get_scanner_config(db: Session = Depends(get_db)):
    """Get user's scanner configuration"""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    config = db.query(ScannerConfig).filter(ScannerConfig.user_id == user.id).first()
    if not config:
        # Create default config
        config = ScannerConfig(user_id=user.id)
        db.add(config)
        db.commit()
        db.refresh(config)

    return config


@router.put("/config", response_model=ScannerConfigResponse)
def update_scanner_config(
    payload: ScannerConfigUpdate,
    db: Session = Depends(get_db),
):
    """Update user's scanner configuration"""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    config = db.query(ScannerConfig).filter(ScannerConfig.user_id == user.id).first()
    if not config:
        config = ScannerConfig(user_id=user.id)
        db.add(config)

    # Update only provided fields
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)
    return config