"""
bKash Agent Send Money

Handles sending money via bKash Agent app.
"""

import subprocess
import logging
import time
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class BKashAgentSendMoney:
    """Handles sending money via bKash Agent"""
    
    def __init__(self, device_id: str):
        self.device_id = device_id
        # These coordinates will need to be configured per device
        # Example coordinates for common UI elements
        self.send_money_button = (500, 600)
        self.recipient_input = (500, 700)
        self.amount_input = (500, 800)
        self.confirm_button = (500, 1000)
    
    def send(
        self,
        recipient_number: str,
        amount: float,
        reference: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send money to recipient.
        
        Args:
            recipient_number: Recipient phone number
            amount: Amount to send
            reference: Optional reference/note
            
        Returns:
            Dict with status, transaction_id, and error
        """
        result = {
            'status': 'failed',
            'transaction_id': None,
            'error': None
        }
        
        try:
            logger.info(f"Sending {amount} to {recipient_number} via bKash Agent")
            
            # Step 1: Tap "Send Money" button
            logger.debug("Tapping Send Money button")
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'tap', 
                 str(self.send_money_button[0]), str(self.send_money_button[1])],
                capture_output=True,
                timeout=2
            )
            time.sleep(2)
            
            # Step 2: Enter recipient number
            logger.debug("Entering recipient number")
            # Clear any existing text
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'keyevent', 'KEYCODE_CTRL_A'],
                capture_output=True,
                timeout=1
            )
            time.sleep(0.5)
            
            # Enter recipient number
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'text', recipient_number],
                capture_output=True,
                timeout=2
            )
            time.sleep(1)
            
            # Step 3: Enter amount
            logger.debug("Entering amount")
            # Tap amount field
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'tap',
                 str(self.amount_input[0]), str(self.amount_input[1])],
                capture_output=True,
                timeout=2
            )
            time.sleep(0.5)
            
            # Clear and enter amount
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'keyevent', 'KEYCODE_CTRL_A'],
                capture_output=True,
                timeout=1
            )
            time.sleep(0.5)
            
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'text', str(int(amount))],
                capture_output=True,
                timeout=2
            )
            time.sleep(1)
            
            # Step 4: Enter reference if provided
            if reference:
                logger.debug("Entering reference")
                # TODO: Implement reference entry if needed
                pass
            
            # Step 5: Tap confirm/next button
            logger.debug("Confirming transaction")
            subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'input', 'tap',
                 str(self.confirm_button[0]), str(self.confirm_button[1])],
                capture_output=True,
                timeout=2
            )
            time.sleep(3)  # Wait for confirmation screen
            
            # Step 6: Enter PIN (will be handled separately)
            # PIN entry is done after this step
            
            result['status'] = 'pending_pin'  # Waiting for PIN
            logger.info("Send money initiated, waiting for PIN")
            return result
            
        except Exception as e:
            logger.error(f"Error sending money: {e}")
            result['error'] = str(e)
            return result
