"""
Device Manager

Assigns Android devices to teams.
Releases devices safely.
"""

import subprocess
import logging
from typing import Optional, List, Dict
from core.exceptions import DeviceException
from core.lock_manager import LockManager

logger = logging.getLogger(__name__)


class DeviceManager:
    """Manages Android devices via ADB"""
    
    def __init__(self, lock_manager: LockManager):
        self.lock_manager = lock_manager
        self.adb_enabled = True  # Will be loaded from config
    
    def get_available_devices(self) -> List[str]:
        """
        Get list of available Android devices via ADB.
        
        Returns:
            List of device IDs
        """
        if not self.adb_enabled:
            logger.warning("ADB is disabled")
            return []
        
        try:
            result = subprocess.run(
                ['adb', 'devices'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            devices = []
            for line in result.stdout.split('\n')[1:]:  # Skip header
                line = line.strip()
                if line and '\tdevice' in line:
                    device_id = line.split('\t')[0]
                    devices.append(device_id)
            
            logger.info(f"Found {len(devices)} available devices: {devices}")
            return devices
            
        except FileNotFoundError:
            logger.error("ADB not found. Make sure ADB is in PATH")
            return []
        except Exception as e:
            logger.error(f"Error getting devices: {e}")
            return []
    
    def assign_device_to_team(self, team_id: int, preferred_device: Optional[str] = None) -> Optional[str]:
        """
        Assign an available device to a team.
        
        Args:
            team_id: Team ID that needs a device
            preferred_device: Preferred device ID (optional)
            
        Returns:
            Device ID if assigned, None if no device available
        """
        available_devices = self.get_available_devices()
        
        if not available_devices:
            logger.warning("No devices available")
            return None
        
        # Try preferred device first
        if preferred_device and preferred_device in available_devices:
            if not self.lock_manager.is_device_locked(preferred_device):
                if self.lock_manager.acquire_device_lock(preferred_device, team_id):
                    logger.info(f"Assigned preferred device {preferred_device} to team {team_id}")
                    return preferred_device
        
        # Find any available device
        for device_id in available_devices:
            if not self.lock_manager.is_device_locked(device_id):
                if self.lock_manager.acquire_device_lock(device_id, team_id):
                    logger.info(f"Assigned device {device_id} to team {team_id}")
                    return device_id
        
        logger.warning(f"No available device for team {team_id}")
        return None
    
    def release_device(self, device_id: str):
        """
        Release a device so it can be used by other teams.
        
        Args:
            device_id: Device ID to release
        """
        self.lock_manager.release_device_lock(device_id)
        logger.info(f"Device {device_id} released")
    
    def check_device_health(self, device_id: str) -> bool:
        """
        Check if a device is healthy and responsive.
        
        Args:
            device_id: Device ID to check
            
        Returns:
            True if device is healthy, False otherwise
        """
        if not self.adb_enabled:
            return False
        
        try:
            result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'echo', 'test'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error checking device health for {device_id}: {e}")
            return False
    
    def get_device_info(self, device_id: str) -> Optional[Dict]:
        """
        Get information about a device.
        
        Args:
            device_id: Device ID
            
        Returns:
            Dict with device info, or None if error
        """
        if not self.adb_enabled:
            return None
        
        try:
            # Get device model
            model_result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'getprop', 'ro.product.model'],
                capture_output=True,
                text=True,
                timeout=5
            )
            model = model_result.stdout.strip() if model_result.returncode == 0 else 'Unknown'
            
            # Get Android version
            version_result = subprocess.run(
                ['adb', '-s', device_id, 'shell', 'getprop', 'ro.build.version.release'],
                capture_output=True,
                text=True,
                timeout=5
            )
            version = version_result.stdout.strip() if version_result.returncode == 0 else 'Unknown'
            
            return {
                'device_id': device_id,
                'model': model,
                'android_version': version,
                'healthy': self.check_device_health(device_id)
            }
        except Exception as e:
            logger.error(f"Error getting device info for {device_id}: {e}")
            return None
