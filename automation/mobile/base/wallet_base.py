"""
Wallet Base Interface - MOST IMPORTANT FILE

This defines the common interface that ALL mobile wallets must implement.
All wallets (bKash Agent, Upay Agent, Rocket, Uddokta) inherit from this.

This ensures:
- Plug-and-play wallet swapping
- Consistent API across all wallets
- Easy to add new wallets in the future
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class WalletBase(ABC):
    """
    Abstract base class for all mobile wallet implementations.
    
    Every wallet (bKash Agent, Upay Agent, Rocket, Uddokta) must implement
    all these methods.
    """
    
    def __init__(self, device_id: str, package_name: str, app_name: str):
        """
        Initialize wallet base
        
        Args:
            device_id: Android device ID (from ADB)
            package_name: App package name (e.g., 'com.bKash.agent')
            app_name: Human-readable app name (e.g., 'bKash Agent')
        """
        self.device_id = device_id
        self.package_name = package_name
        self.app_name = app_name
        logger.info(f"Initialized {self.app_name} wallet for device {device_id}")
    
    @abstractmethod
    def launch_app(self) -> bool:
        """
        Launch the mobile wallet app on the device.
        
        Returns:
            True if app launched successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def enter_pin(self, pin: str) -> bool:
        """
        Enter PIN to unlock the wallet.
        
        Args:
            pin: 4-6 digit PIN string
            
        Returns:
            True if PIN entered successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def send_money(
        self,
        recipient_number: str,
        amount: float,
        reference: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send money to a recipient.
        
        Args:
            recipient_number: Phone number of recipient
            amount: Amount to send
            reference: Optional reference/note
            
        Returns:
            Dict with:
                - status: 'success' or 'failed'
                - transaction_id: Transaction ID if successful
                - error: Error message if failed
        """
        pass
    
    @abstractmethod
    def read_balance(self) -> Optional[float]:
        """
        Read current wallet balance.
        
        Returns:
            Balance as float, or None if failed
        """
        pass
    
    @abstractmethod
    def read_transaction_id(self) -> Optional[str]:
        """
        Read the transaction ID from the last transaction.
        
        This is called after send_money to verify the transaction.
        
        Returns:
            Transaction ID string, or None if not found
        """
        pass
    
    @abstractmethod
    def close_app(self) -> bool:
        """
        Close the wallet app.
        
        Returns:
            True if closed successfully, False otherwise
        """
        pass
    
    def validate_pin(self, pin: str) -> bool:
        """
        Validate PIN format (common validation).
        Can be overridden by specific wallets if needed.
        
        Args:
            pin: PIN string to validate
            
        Returns:
            True if valid format, False otherwise
        """
        if not pin or not isinstance(pin, str):
            return False
        if len(pin) < 4 or len(pin) > 6:
            return False
        if not pin.isdigit():
            return False
        return True
    
    def validate_amount(self, amount: float) -> bool:
        """
        Validate amount (common validation).
        Can be overridden by specific wallets if needed.
        
        Args:
            amount: Amount to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(amount, (int, float)):
            return False
        if amount <= 0:
            return False
        if amount > 100000:  # Common max limit
            return False
        return True
    
    def validate_phone_number(self, phone_number: str) -> bool:
        """
        Validate phone number format (common validation).
        Can be overridden by specific wallets if needed.
        
        Args:
            phone_number: Phone number to validate
            
        Returns:
            True if valid format, False otherwise
        """
        if not phone_number or not isinstance(phone_number, str):
            return False
        # Remove common separators
        cleaned = phone_number.replace('-', '').replace(' ', '').replace('+', '')
        if not cleaned.isdigit():
            return False
        if len(cleaned) < 10 or len(cleaned) > 15:
            return False
        return True
