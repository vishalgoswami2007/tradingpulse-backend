# app/api/scanner.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.scanner_config import ScannerConfig
from app.models.user import User
from app.schemas.scanner import ScannerConfigUpdate, ScannerConfigResponse
from app.api.deps import get_current_user # <-- Import karo

router = APIRouter(prefix="/api/scanner", tags=["Scanner"])


@router.get("/config", response_model=ScannerConfigResponse)
def get_scanner_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Add kiya
):
    """Get logged-in user's scanner configuration"""
    config = db.query(ScannerConfig).filter(ScannerConfig.user_id == current_user.id).first()
    
    if not config:
        # Agar config nahi hai, toh default bana do
        config = ScannerConfig(user_id=current_user.id)
        db.add(config)
        db.commit()
        db.refresh(config)

    return config


@router.put("/config", response_model=ScannerConfigResponse)
def update_scanner_config(
    payload: ScannerConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # <-- Add kiya
):
    """Update logged-in user's scanner configuration"""
    config = db.query(ScannerConfig).filter(ScannerConfig.user_id == current_user.id).first()
    
    if not config:
        config = ScannerConfig(user_id=current_user.id)
        db.add(config)

    # Sirf wahi fields update karo jo bheje gaye hain
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)
    return config