"""
Base OTP service interface
Implement this interface for your specific OTP service
"""

from abc import ABC, abstractmethod
from typing import Optional


class OTPServiceBase(ABC):
    """Base class for OTP services"""
    
    @abstractmethod
    def get_otp(
        self,
        user_id: int,
        phone_number: Optional[str] = None,
        timeout: int = 60
    ) -> Optional[str]:
        """
        Fetch OTP code for a user
        
        Args:
            user_id: User ID
            phone_number: Phone number (optional)
            timeout: Maximum time to wait for OTP in seconds
        
        Returns:
            OTP code as string, or None if not found
        """
        pass
