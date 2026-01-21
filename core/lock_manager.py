"""
Lock Manager

Prevents:
- Same team running twice
- Same device used twice
"""

import os
import time
import logging
from pathlib import Path
from typing import Optional
from core.exceptions import LockException

logger = logging.getLogger(__name__)


class LockManager:
    """Manages resource locks to prevent conflicts"""
    
    def __init__(self, lock_dir: str = 'devices'):
        self.lock_dir = Path(lock_dir)
        self.lock_dir.mkdir(exist_ok=True)
        self.locks = {}  # In-memory lock tracking
    
    def acquire_team_lock(self, team_id: int, timeout: int = 30) -> bool:
        """
        Acquire lock for a team to prevent duplicate runs.
        
        Args:
            team_id: Team ID to lock
            timeout: Lock timeout in seconds
            
        Returns:
            True if lock acquired, False if already locked
        """
        lock_file = self.lock_dir / f"team_{team_id}.lock"
        
        # Check if lock exists and is stale
        if lock_file.exists():
            lock_age = time.time() - lock_file.stat().st_mtime
            if lock_age > timeout:
                logger.warning(f"Removing stale lock for team {team_id} (age: {lock_age}s)")
                try:
                    lock_file.unlink()
                except Exception as e:
                    logger.error(f"Error removing stale lock: {e}")
            else:
                logger.warning(f"Team {team_id} is already locked")
                return False
        
        # Create lock file
        try:
            lock_file.write_text(f"{time.time()}\n{os.getpid()}")
            self.locks[f"team_{team_id}"] = lock_file
            logger.info(f"Lock acquired for team {team_id}")
            return True
        except Exception as e:
            logger.error(f"Error acquiring lock for team {team_id}: {e}")
            return False
    
    def release_team_lock(self, team_id: int):
        """Release lock for a team"""
        lock_file = self.lock_dir / f"team_{team_id}.lock"
        
        try:
            if lock_file.exists():
                lock_file.unlink()
            if f"team_{team_id}" in self.locks:
                del self.locks[f"team_{team_id}"]
            logger.info(f"Lock released for team {team_id}")
        except Exception as e:
            logger.error(f"Error releasing lock for team {team_id}: {e}")
    
    def acquire_device_lock(self, device_id: str, team_id: int, timeout: int = 300) -> bool:
        """
        Acquire lock for a device to prevent concurrent use.
        
        Args:
            device_id: Device ID to lock
            team_id: Team ID using the device
            timeout: Lock timeout in seconds (default 5 minutes)
            
        Returns:
            True if lock acquired, False if already locked
        """
        lock_file = self.lock_dir / f"device_{device_id}.lock"
        
        # Check if lock exists and is stale
        if lock_file.exists():
            lock_age = time.time() - lock_file.stat().st_mtime
            if lock_age > timeout:
                logger.warning(f"Removing stale lock for device {device_id} (age: {lock_age}s)")
                try:
                    lock_file.unlink()
                except Exception as e:
                    logger.error(f"Error removing stale lock: {e}")
            else:
                # Check if locked by different team
                try:
                    content = lock_file.read_text().strip().split('\n')
                    if len(content) >= 2:
                        locked_by_team = int(content[1])
                        if locked_by_team != team_id:
                            logger.warning(f"Device {device_id} is locked by team {locked_by_team}")
                            return False
                except Exception:
                    pass
                
                logger.warning(f"Device {device_id} is already locked")
                return False
        
        # Create lock file
        try:
            lock_file.write_text(f"{time.time()}\n{team_id}\n{os.getpid()}")
            self.locks[f"device_{device_id}"] = lock_file
            logger.info(f"Lock acquired for device {device_id} by team {team_id}")
            return True
        except Exception as e:
            logger.error(f"Error acquiring lock for device {device_id}: {e}")
            return False
    
    def release_device_lock(self, device_id: str):
        """Release lock for a device"""
        lock_file = self.lock_dir / f"device_{device_id}.lock"
        
        try:
            if lock_file.exists():
                lock_file.unlink()
            if f"device_{device_id}" in self.locks:
                del self.locks[f"device_{device_id}"]
            logger.info(f"Lock released for device {device_id}")
        except Exception as e:
            logger.error(f"Error releasing lock for device {device_id}: {e}")
    
    def is_team_locked(self, team_id: int) -> bool:
        """Check if team is locked"""
        lock_file = self.lock_dir / f"team_{team_id}.lock"
        return lock_file.exists()
    
    def is_device_locked(self, device_id: str) -> bool:
        """Check if device is locked"""
        lock_file = self.lock_dir / f"device_{device_id}.lock"
        return lock_file.exists()
    
    def cleanup_stale_locks(self, timeout: int = 300):
        """Clean up all stale locks"""
        try:
            for lock_file in self.lock_dir.glob("*.lock"):
                lock_age = time.time() - lock_file.stat().st_mtime
                if lock_age > timeout:
                    logger.info(f"Removing stale lock: {lock_file.name}")
                    lock_file.unlink()
        except Exception as e:
            logger.error(f"Error cleaning up stale locks: {e}")
