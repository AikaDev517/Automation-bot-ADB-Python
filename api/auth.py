"""
Authentication API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from werkzeug.security import check_password_hash
from database.session import get_db
from database.models import Admin
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    user_id: Optional[int] = None
    username: Optional[str] = None
    is_super_admin: Optional[bool] = None
    error: Optional[str] = None


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login endpoint"""
    try:
        with get_db() as db:
            admin = db.query(Admin).filter(
                Admin.username == request.username,
                Admin.is_active == True
            ).first()
            
            if admin and check_password_hash(admin.password_hash, request.password):
                # Update last login
                admin.last_login = datetime.utcnow()
                db.commit()
                
                return LoginResponse(
                    success=True,
                    token="session-token",  # TODO: Implement JWT tokens
                    user_id=admin.id,
                    username=admin.username,
                    is_super_admin=admin.is_super_admin
                )
            
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during login: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/logout")
async def logout():
    """Logout endpoint"""
    return {"success": True, "message": "Logged out"}


@router.get("/me")
async def get_current_user():
    """Get current user info"""
    # TODO: Implement proper user retrieval
    return {
        "user_id": 1,
        "username": "admin"
    }
