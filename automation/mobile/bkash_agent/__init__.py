"""
bKash Agent Wallet Implementation

Complete implementation of bKash Agent wallet following wallet_base interface.
"""

from automation.mobile.bkash_agent.launcher import BKashAgentLauncher
from automation.mobile.bkash_agent.pin_input import BKashAgentPINInput
from automation.mobile.bkash_agent.send_money import BKashAgentSendMoney
from automation.mobile.bkash_agent.balance_reader import BKashAgentBalanceReader
from automation.mobile.bkash_agent.transaction_reader import BKashAgentTransactionReader
from automation.mobile.base.wallet_base import WalletBase
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class BKashAgentWallet(WalletBase):
    """
    bKash Agent wallet implementation.
    
    Implements all methods from WalletBase interface.
    """
    
    def __init__(self, device_id: str):
        super().__init__(
            device_id=device_id,
            package_name="com.bKash.agent",
            app_name="bKash Agent"
        )
        
        # Initialize components
        self.launcher = BKashAgentLauncher(device_id)
        self.pin_input = BKashAgentPINInput(device_id)
        self.send_money_handler = BKashAgentSendMoney(device_id)
        self.balance_reader = BKashAgentBalanceReader(device_id)
        self.transaction_reader = BKashAgentTransactionReader(device_id)
    
    def launch_app(self) -> bool:
        """Launch bKash Agent app"""
        return self.launcher.launch()
    
    def enter_pin(self, pin: str) -> bool:
        """Enter PIN to unlock wallet"""
        if not self.validate_pin(pin):
            logger.error(f"Invalid PIN format: {pin}")
            return False
        return self.pin_input.enter_pin(pin)
    
    def send_money(
        self,
        recipient_number: str,
        amount: float,
        reference: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send money to recipient"""
        # Validate inputs
        if not self.validate_amount(amount):
            return {
                'status': 'failed',
                'transaction_id': None,
                'error': f'Invalid amount: {amount}'
            }
        
        if not self.validate_phone_number(recipient_number):
            return {
                'status': 'failed',
                'transaction_id': None,
                'error': f'Invalid phone number: {recipient_number}'
            }
        
        # Send money
        result = self.send_money_handler.send(recipient_number, amount, reference)
        
        # If PIN is required, it will be handled separately
        if result['status'] == 'pending_pin':
            # PIN entry will be done by calling enter_pin() after this
            return result
        
        # If successful, read transaction ID
        if result['status'] == 'success':
            transaction_id = self.read_transaction_id()
            if transaction_id:
                result['transaction_id'] = transaction_id
        
        return result
    
    def read_balance(self) -> Optional[float]:
        """Read current wallet balance"""
        return self.balance_reader.read_balance()
    
    def read_transaction_id(self) -> Optional[str]:
        """Read transaction ID from last transaction"""
        return self.transaction_reader.read_transaction_id()
    
    def close_app(self) -> bool:
        """Close bKash Agent app"""
        try:
            import subprocess
            result = subprocess.run(
                ['adb', '-s', self.device_id, 'shell', 'am', 'force-stop', self.package_name],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error closing app: {e}")
            return False
