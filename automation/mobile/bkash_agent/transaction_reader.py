"""
bKash Agent Transaction Reader

Reads transaction ID from bKash Agent app after transaction.
"""

import subprocess
import logging
import re
import time
from typing import Optional

logger = logging.getLogger(__name__)


class BKashAgentTransactionReader:
    """Reads transaction ID from bKash Agent app"""
    
    def __init__(self, device_id: str):
        self.device_id = device_id
    
    def read_transaction_id(self) -> Optional[str]:
        """
        Read transaction ID from the last transaction.
        
        This is called after send_money to verify the transaction.
        
        Returns:
            Transaction ID string, or None if not found
        """
        try:
            logger.info(f"Reading transaction ID from bKash Agent on device {self.device_id}")
            
            # Wait a bit for transaction confirmation screen
            time.sleep(2)
            
            # Take screenshot
            screenshot_path = f"/sdcard/bkash_txn_{int(time.time())}.png"
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'screencap', '-p', screenshot_path],
                capture_output=True,
                timeout=5
            )
            
            # Pull screenshot
            local_path = f"temp_txn_{self.device_id}.png"
            subprocess.run(
                ['adb', '-s', self.device_id, 'pull', screenshot_path, local_path],
                capture_output=True,
                timeout=5
            )
            
            # TODO: Use OCR to extract transaction ID
            # For now, return None as placeholder
            logger.warning("Transaction ID reading not fully implemented - needs OCR")
            return None
            
            # Example OCR extraction:
            # import pytesseract
            # from PIL import Image
            # image = Image.open(local_path)
            # text = pytesseract.image_to_string(image)
            # transaction_id = self._extract_transaction_id_from_text(text)
            # return transaction_id
            
        except Exception as e:
            logger.error(f"Error reading transaction ID: {e}")
            return None
    
    def _extract_transaction_id_from_text(self, text: str) -> Optional[str]:
        """Extract transaction ID from OCR text"""
        try:
            # Look for transaction ID patterns
            # bKash transaction IDs are typically alphanumeric
            patterns = [
                r'Transaction\s+ID[:\s]+([A-Z0-9]+)',
                r'TXN[:\s]+([A-Z0-9]+)',
                r'ID[:\s]+([A-Z0-9]{8,})',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
            
            return None
        except Exception:
            return None
