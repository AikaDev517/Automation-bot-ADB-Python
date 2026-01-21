"""
bKash Agent PIN Input

Handles PIN entry for bKash Agent app.
"""

import subprocess
import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


class BKashAgentPINInput:
    """Handles PIN input for bKash Agent"""
    
    def __init__(self, device_id: str):
        self.device_id = device_id
        # bKash Agent PIN button coordinates (will need to be configured per device)
        # These are example coordinates - should be configured based on device resolution
        self.pin_buttons = {
            '1': (300, 800),
            '2': (500, 800),
            '3': (700, 800),
            '4': (300, 950),
            '5': (500, 950),
            '6': (700, 950),
            '7': (300, 1100),
            '8': (500, 1100),
            '9': (700, 1100),
            '0': (500, 1250),
        }
    
    def enter_pin(self, pin: str) -> bool:
        """
        Enter PIN by tapping on-screen buttons.
        
        Args:
            pin: 4-6 digit PIN string
            
        Returns:
            True if PIN entered successfully, False otherwise
        """
        try:
            if not pin or len(pin) < 4 or len(pin) > 6:
                logger.error(f"Invalid PIN format: {pin}")
                return False
            
            logger.info(f"Entering PIN on device {self.device_id}")
            
            # Enter each digit
            for digit in pin:
                if digit not in self.pin_buttons:
                    logger.error(f"Invalid PIN digit: {digit}")
                    return False
                
                x, y = self.pin_buttons[digit]
                
                # Tap the button
                subprocess.run(
                    ['adb', '-s', self.device_id, 'shell', 'input', 'tap', str(x), str(y)],
                    capture_output=True,
                    timeout=2
                )
                
                time.sleep(0.5)  # Wait between taps
            
            logger.info("PIN entered successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error entering PIN: {e}")
            return False
    
    def clear_pin(self) -> bool:
        """Clear PIN input (if there's a clear/back button)"""
        try:
            # Tap back button or clear button
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'keyevent', 'KEYCODE_BACK'],
                capture_output=True,
                timeout=2
            )
            return True
        except Exception:
            return False
