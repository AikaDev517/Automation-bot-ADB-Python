"""
bKash Agent Balance Reader

Reads balance from bKash Agent app using OCR or UI automation.
"""

import subprocess
import logging
import re
import time
from typing import Optional

logger = logging.getLogger(__name__)


class BKashAgentBalanceReader:
    """Reads balance from bKash Agent app"""
    
    def __init__(self, device_id: str):
        self.device_id = device_id
    
    def read_balance(self) -> Optional[float]:
        """
        Read current balance from the app.
        
        Uses screen capture and OCR or UI element extraction.
        
        Returns:
            Balance as float, or None if failed
        """
        try:
            logger.info(f"Reading balance from bKash Agent on device {self.device_id}")
            
            # Method 1: Try to get balance via UI dump
            # This is device-specific and may need adjustment
            result = subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'uiautomator', 'dump', '/dev/tty'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Method 2: Take screenshot and use OCR
            # For now, we'll use a simpler approach with screen capture
            screenshot_path = f"/sdcard/bkash_balance_{int(time.time())}.png"
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'screencap', '-p', screenshot_path],
                capture_output=True,
                timeout=5
            )
            
            # Pull screenshot
            local_path = f"temp_balance_{self.device_id}.png"
            subprocess.run(
                ['adb', '-s', self.device_id, 'pull', screenshot_path, local_path],
                capture_output=True,
                timeout=5
            )
            
            # TODO: Use OCR library (like pytesseract) to extract balance
            # For now, return None as placeholder
            logger.warning("Balance reading not fully implemented - needs OCR")
            return None
            
            # Example OCR extraction:
            # import pytesseract
            # from PIL import Image
            # image = Image.open(local_path)
            # text = pytesseract.image_to_string(image)
            # balance = self._extract_balance_from_text(text)
            # return balance
            
        except Exception as e:
            logger.error(f"Error reading balance: {e}")
            return None
    
    def _extract_balance_from_text(self, text: str) -> Optional[float]:
        """Extract balance from OCR text"""
        try:
            # Look for balance patterns like "Balance: 1,234.56" or "৳1,234.56"
            patterns = [
                r'Balance[:\s]+([\d,]+\.?\d*)',
                r'৳\s*([\d,]+\.?\d*)',
                r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    balance_str = match.group(1).replace(',', '')
                    return float(balance_str)
            
            return None
        except Exception:
            return None
