"""
Devices API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.device_manager import DeviceManager
from core.lock_manager import LockManager
from database.session import get_db
from database.models import Device, Team, TeamStatus

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize managers (in production, use dependency injection)
_lock_manager = LockManager()
_device_manager = DeviceManager(_lock_manager)


def _device_to_dict(device: Device, device_info: Optional[Dict] = None) -> Dict:
    """Convert Device model to dictionary"""
    result = {
        "id": device.id,
        "device_id": device.device_id,
        "name": device.name,
        "model": device.model or (device_info.get('model') if device_info else None),
        "team_id": device.team_id,
        "is_active": device.is_active,
        "is_available": device.is_available,
        "created_at": device.created_at.isoformat() if device.created_at else None,
        "updated_at": device.updated_at.isoformat() if device.updated_at else None,
        "android_version": device_info.get('android_version') if device_info else None,
        "healthy": device_info.get('healthy', True) if device_info else True
    }
    
    # Get assigned team from TeamStatus
    with get_db() as db:
        team_status = db.query(TeamStatus).filter(
            TeamStatus.active_device_id == device.id
        ).first()
        if team_status:
            result['assigned_to'] = team_status.team_id
        else:
            result['assigned_to'] = None
    
    # Check if device is locked
    result['locked'] = _lock_manager.is_device_locked(device.device_id)
    
    return result


@router.get("/")
async def get_devices():
    """Get all devices"""
    try:
        with get_db() as db:
            # Get devices from database
            db_devices = db.query(Device).all()
            
            # Also get ADB devices
            adb_devices = _device_manager.get_available_devices()
            adb_device_map = {}
            for device_id in adb_devices:
                info = _device_manager.get_device_info(device_id)
                if info:
                    adb_device_map[device_id] = info
            
            device_list = []
            for device in db_devices:
                device_info = adb_device_map.get(device.device_id)
                device_list.append(_device_to_dict(device, device_info))
            
            # Also include ADB devices not in database
            for device_id, info in adb_device_map.items():
                if not any(d['device_id'] == device_id for d in device_list):
                    device_list.append({
                        "device_id": device_id,
                        "model": info.get('model', 'Unknown'),
                        "android_version": info.get('android_version', 'Unknown'),
                        "healthy": info.get('healthy', True),
                        "locked": _lock_manager.is_device_locked(device_id),
                        "assigned_to": None,
                        "id": None,
                        "name": None,
                        "team_id": None,
                        "is_active": False,
                        "is_available": True
                    })
            
            return {"devices": device_list, "count": len(device_list)}
    except Exception as e:
        logger.error(f"Error getting devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scan")
async def scan_devices():
    """Scan for new devices"""
    try:
        devices = _device_manager.get_available_devices()
        return {"success": True, "devices_found": len(devices), "devices": devices}
    except Exception as e:
        logger.error(f"Error scanning devices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{device_id}")
async def get_device(device_id: str):
    """Get specific device info"""
    try:
        with get_db() as db:
            # Try to find device in database by device_id (ADB ID)
            device = db.query(Device).filter(Device.device_id == device_id).first()
            
            # Get ADB device info
            adb_info = _device_manager.get_device_info(device_id)
            
            if device:
                return _device_to_dict(device, adb_info)
            elif adb_info:
                # Device exists in ADB but not in database
                adb_info['locked'] = _lock_manager.is_device_locked(device_id)
                adb_info['assigned_to'] = None
                adb_info['id'] = None
                adb_info['team_id'] = None
                return adb_info
            else:
                raise HTTPException(status_code=404, detail="Device not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting device {device_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{device_id}/health")
async def check_device_health(device_id: str):
    """Check device health"""
    try:
        healthy = _device_manager.check_device_health(device_id)
        return {"device_id": device_id, "healthy": healthy}
    except Exception as e:
        logger.error(f"Error checking device health: {e}")
        raise HTTPException(status_code=500, detail=str(e))
