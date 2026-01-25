"""
Wallets API endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.session import get_db
from database.models import Wallet, Team, Device

logger = logging.getLogger(__name__)

router = APIRouter()


class WalletCreate(BaseModel):
    team_id: int
    device_id: Optional[int] = None
    wallet_type: str  # bkash, rocket, nagad, upay, etc.
    phone_number: str
    pin: Optional[str] = None
    is_active: bool = True


class WalletUpdate(BaseModel):
    device_id: Optional[int] = None
    wallet_type: Optional[str] = None
    phone_number: Optional[str] = None
    pin: Optional[str] = None
    balance: Optional[float] = None
    is_active: Optional[bool] = None


def _wallet_to_dict(wallet: Wallet) -> Dict:
    """Convert Wallet model to dictionary"""
    return {
        "id": wallet.id,
        "team_id": wallet.team_id,
        "device_id": wallet.device_id,
        "wallet_type": wallet.wallet_type,
        "phone_number": wallet.phone_number,
        "balance": float(wallet.balance) if wallet.balance else 0.00,
        "last_balance_check": wallet.last_balance_check.isoformat() if wallet.last_balance_check else None,
        "is_active": wallet.is_active,
        "created_at": wallet.created_at.isoformat() if wallet.created_at else None,
        "updated_at": wallet.updated_at.isoformat() if wallet.updated_at else None,
        "platform": wallet.wallet_type,  # For backward compatibility
        "account": wallet.phone_number,  # For backward compatibility
        "currency": "BDT"  # Default currency
    }


@router.get("/")
async def get_wallets():
    """Get all wallets"""
    try:
        with get_db() as db:
            wallets = db.query(Wallet).all()
            wallet_list = [_wallet_to_dict(wallet) for wallet in wallets]
            
            return {"wallets": wallet_list, "count": len(wallet_list)}
    except Exception as e:
        logger.error(f"Error getting wallets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{wallet_id}")
async def get_wallet(wallet_id: int):
    """Get specific wallet"""
    try:
        with get_db() as db:
            wallet = db.query(Wallet).filter(Wallet.id == wallet_id).first()
            if not wallet:
                raise HTTPException(status_code=404, detail="Wallet not found")
            
            return _wallet_to_dict(wallet)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting wallet {wallet_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/")
async def create_wallet(wallet_data: WalletCreate):
    """Create a new wallet"""
    try:
        with get_db() as db:
            # Verify team exists
            team = db.query(Team).filter(Team.id == wallet_data.team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            # Verify device exists if provided
            if wallet_data.device_id:
                device = db.query(Device).filter(Device.id == wallet_data.device_id).first()
                if not device:
                    raise HTTPException(status_code=404, detail="Device not found")
            
            wallet = Wallet(
                team_id=wallet_data.team_id,
                device_id=wallet_data.device_id,
                wallet_type=wallet_data.wallet_type,
                phone_number=wallet_data.phone_number,
                pin=wallet_data.pin,
                is_active=wallet_data.is_active
            )
            db.add(wallet)
            db.commit()
            db.refresh(wallet)
            
            return {
                "success": True,
                "id": wallet.id,
                "wallet": _wallet_to_dict(wallet)
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating wallet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{wallet_id}")
async def update_wallet(wallet_id: int, wallet_data: WalletUpdate):
    """Update a wallet"""
    try:
        with get_db() as db:
            wallet = db.query(Wallet).filter(Wallet.id == wallet_id).first()
            if not wallet:
                raise HTTPException(status_code=404, detail="Wallet not found")
            
            if wallet_data.device_id is not None:
                wallet.device_id = wallet_data.device_id
            if wallet_data.wallet_type is not None:
                wallet.wallet_type = wallet_data.wallet_type
            if wallet_data.phone_number is not None:
                wallet.phone_number = wallet_data.phone_number
            if wallet_data.pin is not None:
                wallet.pin = wallet_data.pin
            if wallet_data.balance is not None:
                wallet.balance = wallet_data.balance
            if wallet_data.is_active is not None:
                wallet.is_active = wallet_data.is_active
            
            db.commit()
            db.refresh(wallet)
            
            return {
                "success": True,
                "wallet": _wallet_to_dict(wallet)
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating wallet {wallet_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{wallet_id}/refresh")
async def refresh_wallet_balance(wallet_id: int):
    """Refresh wallet balance"""
    try:
        # TODO: Implement actual balance refresh from wallet service
        # For now, just return success
        return {"success": True, "message": f"Balance refresh requested for wallet {wallet_id}"}
    except Exception as e:
        logger.error(f"Error refreshing wallet {wallet_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
