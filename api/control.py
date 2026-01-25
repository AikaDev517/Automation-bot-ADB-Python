"""
Control API endpoints for system control
"""

from fastapi import APIRouter, HTTPException
from typing import Dict
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.bot_manager import BotManager
from core.team_manager import TeamManager
from core.lock_manager import LockManager
from core.device_manager import DeviceManager
from core.state_manager import StateManager

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize managers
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


@router.get("/stats")
async def get_stats():
    """Get system statistics"""
    try:
        teams = _team_manager.get_active_teams()
        devices = _device_manager.get_available_devices()
        running_bots = _bot_manager.get_running_teams()
        
        return {
            "teams": len(teams),
            "devices": len(devices),
            "running_bots": len(running_bots),
            "errors": 0  # TODO: Track recent errors
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop-all")
async def stop_all_bots():
    """Stop all running bots"""
    try:
        _bot_manager.stop_all_bots()
        return {"success": True, "message": "All bots stopped"}
    except Exception as e:
        logger.error(f"Error stopping all bots: {e}")
        raise HTTPException(status_code=500, detail=str(e))
