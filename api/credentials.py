"""
Credentials API endpoints for managing Management.io and Reddy credentials
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.session import get_db
from database.models import ManagementCredential, ReddyCredential, Team

logger = logging.getLogger(__name__)

router = APIRouter()


class ManagementCredentialCreate(BaseModel):
    team_id: int
    username: str
    password: str
    is_active: bool = True


class ManagementCredentialUpdate(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None


class ReddyCredentialCreate(BaseModel):
    team_id: int
    api_key: str
    api_secret: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: bool = True


class ReddyCredentialUpdate(BaseModel):
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("/management/{team_id}")
async def get_management_credential(team_id: int):
    """Get Management.io credentials for a team"""
    try:
        with get_db() as db:
            cred = db.query(ManagementCredential).filter(
                ManagementCredential.team_id == team_id
            ).first()
            
            if not cred:
                raise HTTPException(status_code=404, detail="Management credentials not found")
            
            return {
                "id": cred.id,
                "team_id": cred.team_id,
                "username": cred.username,
                "is_active": cred.is_active,
                "created_at": cred.created_at.isoformat() if cred.created_at else None,
                "updated_at": cred.updated_at.isoformat() if cred.updated_at else None
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting management credentials for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/management")
async def create_management_credential(cred_data: ManagementCredentialCreate):
    """Create Management.io credentials for a team"""
    try:
        with get_db() as db:
            # Verify team exists
            team = db.query(Team).filter(Team.id == cred_data.team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            # Check if credentials already exist
            existing = db.query(ManagementCredential).filter(
                ManagementCredential.team_id == cred_data.team_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Management credentials already exist for this team")
            
            cred = ManagementCredential(
                team_id=cred_data.team_id,
                username=cred_data.username,
                password=cred_data.password,
                is_active=cred_data.is_active
            )
            db.add(cred)
            db.commit()
            db.refresh(cred)
            
            return {
                "success": True,
                "id": cred.id,
                "team_id": cred.team_id
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating management credentials: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/management/{team_id}")
async def update_management_credential(team_id: int, cred_data: ManagementCredentialUpdate):
    """Update Management.io credentials for a team"""
    try:
        with get_db() as db:
            cred = db.query(ManagementCredential).filter(
                ManagementCredential.team_id == team_id
            ).first()
            
            if not cred:
                raise HTTPException(status_code=404, detail="Management credentials not found")
            
            if cred_data.username is not None:
                cred.username = cred_data.username
            if cred_data.password is not None:
                cred.password = cred_data.password
            if cred_data.is_active is not None:
                cred.is_active = cred_data.is_active
            
            db.commit()
            db.refresh(cred)
            
            return {
                "success": True,
                "id": cred.id,
                "team_id": cred.team_id
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating management credentials for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reddy/{team_id}")
async def get_reddy_credential(team_id: int):
    """Get Reddy credentials for a team"""
    try:
        with get_db() as db:
            cred = db.query(ReddyCredential).filter(
                ReddyCredential.team_id == team_id
            ).first()
            
            if not cred:
                raise HTTPException(status_code=404, detail="Reddy credentials not found")
            
            return {
                "id": cred.id,
                "team_id": cred.team_id,
                "api_key": cred.api_key,
                "phone_number": cred.phone_number,
                "is_active": cred.is_active,
                "created_at": cred.created_at.isoformat() if cred.created_at else None,
                "updated_at": cred.updated_at.isoformat() if cred.updated_at else None
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting Reddy credentials for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reddy")
async def create_reddy_credential(cred_data: ReddyCredentialCreate):
    """Create Reddy credentials for a team"""
    try:
        with get_db() as db:
            # Verify team exists
            team = db.query(Team).filter(Team.id == cred_data.team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            # Check if credentials already exist
            existing = db.query(ReddyCredential).filter(
                ReddyCredential.team_id == cred_data.team_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="Reddy credentials already exist for this team")
            
            cred = ReddyCredential(
                team_id=cred_data.team_id,
                api_key=cred_data.api_key,
                api_secret=cred_data.api_secret,
                phone_number=cred_data.phone_number,
                is_active=cred_data.is_active
            )
            db.add(cred)
            db.commit()
            db.refresh(cred)
            
            return {
                "success": True,
                "id": cred.id,
                "team_id": cred.team_id
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating Reddy credentials: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/reddy/{team_id}")
async def update_reddy_credential(team_id: int, cred_data: ReddyCredentialUpdate):
    """Update Reddy credentials for a team"""
    try:
        with get_db() as db:
            cred = db.query(ReddyCredential).filter(
                ReddyCredential.team_id == team_id
            ).first()
            
            if not cred:
                raise HTTPException(status_code=404, detail="Reddy credentials not found")
            
            if cred_data.api_key is not None:
                cred.api_key = cred_data.api_key
            if cred_data.api_secret is not None:
                cred.api_secret = cred_data.api_secret
            if cred_data.phone_number is not None:
                cred.phone_number = cred_data.phone_number
            if cred_data.is_active is not None:
                cred.is_active = cred_data.is_active
            
            db.commit()
            db.refresh(cred)
            
            return {
                "success": True,
                "id": cred.id,
                "team_id": cred.team_id
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating Reddy credentials for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
