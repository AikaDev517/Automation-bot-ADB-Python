"""
bKash Agent Launcher

Launches the bKash Agent app on Android device via ADB.
"""

import subprocess
import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


class BKashAgentLauncher:
    """Handles launching bKash Agent app"""
    
    def __init__(self, device_id: str):
        self.device_id = device_id
        self.package_name = "com.bKash.agent"  # bKash Agent package name
    
    def launch(self) -> bool:
        """
        Launch bKash Agent app.
        
        Returns:
            True if launched successfully, False otherwise
        """
        try:
            logger.info(f"Launching bKash Agent on device {self.device_id}")
            
            # Stop app if already running
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'am', 'force-stop', self.package_name],
                capture_output=True,
                timeout=5
            )
            time.sleep(1)
            
            # Launch app
            result = subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'monkey', '-p', self.package_name, '-c', 'android.intent.category.LAUNCHER', '1'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                # Wait for app to load
                time.sleep(3)
                logger.info(f"bKash Agent launched successfully on device {self.device_id}")
                return True
            else:
                logger.error(f"Failed to launch bKash Agent: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error launching bKash Agent: {e}")
            return False
    
    def is_running(self) -> bool:
        """Check if app is running"""
        try:
            result = subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'pidof', self.package_name],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0 and result.stdout.strip() != ""
        except Exception:
            return False
