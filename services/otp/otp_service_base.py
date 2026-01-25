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
        team_id: int,
        phone_number: Optional[str] = None,
        timeout: int = 60,
        user_id: Optional[int] = None  # Backward compatibility - treated as team_id
    ) -> Optional[str]:
        """
        Fetch OTP code for a team
        
        Args:
            team_id: Team ID (preferred)
            phone_number: Phone number (optional)
            timeout: Maximum time to wait for OTP in seconds
            user_id: User ID (for backward compatibility, treated as team_id)
        
        Returns:
            OTP code as string, or None if not found
        """
        pass
