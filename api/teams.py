"""
Teams API endpoints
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
from database.models import Team, ManagementCredential, ReddyCredential, Device, Wallet, TeamStatus, TeamRules
from core.team_manager import TeamManager
from core.bot_manager import BotManager
from core.lock_manager import LockManager
from core.device_manager import DeviceManager
from core.state_manager import StateManager

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize managers (in production, use dependency injection)
_lock_manager = LockManager()
_device_manager = DeviceManager(_lock_manager)
_state_manager = StateManager()
_team_manager = TeamManager()
_bot_manager = BotManager(
    team_manager=_team_manager,
    lock_manager=_lock_manager,
    device_manager=_device_manager,
    state_manager=_state_manager
)


class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None
    is_active: bool = True


class TeamUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


@router.get("/")
async def get_teams():
    """Get all teams"""
    try:
        teams = _team_manager.get_active_teams()
        
        # Add bot running status
        for team in teams:
            team['bot_running'] = _bot_manager.is_bot_running(team['id'])
            # Get state
            state = _state_manager.load_state(team['id'])
            if state:
                team['status'] = state.get('status', 'unknown')
            else:
                team['status'] = 'stopped'
        
        return {"teams": teams, "count": len(teams)}
    except Exception as e:
        logger.error(f"Error getting teams: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{team_id}")
async def get_team(team_id: int):
    """Get specific team with all related data"""
    try:
        with get_db() as db:
            team = db.query(Team).filter(Team.id == team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            team_dict = _team_manager._team_to_dict(team)
            team_dict['bot_running'] = _bot_manager.is_bot_running(team_id)
            
            # Get state
            state = _state_manager.load_state(team_id)
            if state:
                team_dict['state'] = state
            
            # Get management credentials
            mgmt_cred = db.query(ManagementCredential).filter(
                ManagementCredential.team_id == team_id
            ).first()
            if mgmt_cred:
                team_dict['management_credential'] = {
                    'id': mgmt_cred.id,
                    'username': mgmt_cred.username,
                    'is_active': mgmt_cred.is_active
                }
            
            # Get Reddy credentials
            reddy_cred = db.query(ReddyCredential).filter(
                ReddyCredential.team_id == team_id
            ).first()
            if reddy_cred:
                team_dict['reddy_credential'] = {
                    'id': reddy_cred.id,
                    'phone_number': reddy_cred.phone_number,
                    'is_active': reddy_cred.is_active
                }
            
            # Get devices
            devices = db.query(Device).filter(Device.team_id == team_id).all()
            team_dict['devices'] = [
                {
                    'id': d.id,
                    'device_id': d.device_id,
                    'name': d.name,
                    'model': d.model,
                    'is_active': d.is_active,
                    'is_available': d.is_available
                }
                for d in devices
            ]
            
            # Get wallets
            wallets = db.query(Wallet).filter(Wallet.team_id == team_id).all()
            team_dict['wallets'] = [
                {
                    'id': w.id,
                    'wallet_type': w.wallet_type,
                    'phone_number': w.phone_number,
                    'balance': float(w.balance) if w.balance else 0.00,
                    'is_active': w.is_active
                }
                for w in wallets
            ]
            
            # Get team status
            team_status = db.query(TeamStatus).filter(
                TeamStatus.team_id == team_id
            ).first()
            if team_status:
                team_dict['team_status'] = {
                    'active_device_id': team_status.active_device_id,
                    'active_wallet_id': team_status.active_wallet_id,
                    'is_processing': team_status.is_processing,
                    'last_action_at': team_status.last_action_at.isoformat() if team_status.last_action_at else None,
                    'last_action_type': team_status.last_action_type
                }
            
            # Get team rules
            team_rules = db.query(TeamRules).filter(
                TeamRules.team_id == team_id
            ).first()
            if team_rules:
                team_dict['team_rules'] = {
                    'mode': team_rules.mode,
                    'max_daily_limit': float(team_rules.max_daily_limit) if team_rules.max_daily_limit else None,
                    'allow_duplicates': team_rules.allow_duplicates,
                    'time_gap_seconds': team_rules.time_gap_seconds,
                    'max_amount_per_transaction': float(team_rules.max_amount_per_transaction) if team_rules.max_amount_per_transaction else None,
                    'require_balance_check': team_rules.require_balance_check
                }
            
            return team_dict
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/")
async def create_team(team_data: TeamCreate):
    """Create a new team"""
    try:
        with get_db() as db:
            team = Team(
                name=team_data.name,
                description=team_data.description,
                is_active=team_data.is_active
            )
            db.add(team)
            db.commit()
            db.refresh(team)
            
            return {
                "success": True,
                "id": team.id,
                "team": _team_manager._team_to_dict(team)
            }
    except Exception as e:
        logger.error(f"Error creating team: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{team_id}")
async def update_team(team_id: int, team_data: TeamUpdate):
    """Update a team"""
    try:
        with get_db() as db:
            team = db.query(Team).filter(Team.id == team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            if team_data.name is not None:
                team.name = team_data.name
            if team_data.description is not None:
                team.description = team_data.description
            if team_data.is_active is not None:
                team.is_active = team_data.is_active
            
            db.commit()
            db.refresh(team)
            
            return {
                "success": True,
                "team": _team_manager._team_to_dict(team)
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{team_id}/start")
async def start_team_bot(team_id: int):
    """Start bot for a team"""
    try:
        success = _bot_manager.start_bot(team_id)
        if success:
            return {"success": True, "message": f"Bot started for team {team_id}"}
        else:
            return {"success": False, "error": "Bot is already running or failed to start"}
    except Exception as e:
        logger.error(f"Error starting bot for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{team_id}/stop")
async def stop_team_bot(team_id: int):
    """Stop bot for a team"""
    try:
        success = _bot_manager.stop_bot(team_id)
        if success:
            return {"success": True, "message": f"Bot stopped for team {team_id}"}
        else:
            return {"success": False, "error": "Bot is not running"}
    except Exception as e:
        logger.error(f"Error stopping bot for team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{team_id}")
async def delete_team(team_id: int):
    """Delete a team (soft delete by setting is_active=False)"""
    try:
        with get_db() as db:
            team = db.query(Team).filter(Team.id == team_id).first()
            if not team:
                raise HTTPException(status_code=404, detail="Team not found")
            
            # Stop bot if running
            if _bot_manager.is_bot_running(team_id):
                _bot_manager.stop_bot(team_id)
            
            # Soft delete
            team.is_active = False
            db.commit()
            
            return {"success": True, "message": f"Team {team_id} deactivated"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting team {team_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
