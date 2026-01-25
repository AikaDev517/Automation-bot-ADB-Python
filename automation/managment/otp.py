from automation.browser.context_manager import ContextManager
from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element
from playwright.sync_api import Page
from typing import Optional
import logging
import time

logger = logging.getLogger(__name__)


class OTPHandler:
    """Handles OTP input for managment.io login"""
    
    def __init__(self, context_manager: ContextManager, otp_service=None):
        self.context_manager = context_manager
        self.otp_service = otp_service
        self.selectors = ManagmentSelectors()
    
    def is_otp_required(self, page: Page) -> bool:
        """Check if OTP is required on the current page"""
        try:
            # Check for OTP input field
            if wait_for_element(page, self.selectors.OTP_INPUT, timeout=3000):
                logger.info("OTP input field detected")
                return True
            
            # Check for OTP required indicator text
            if wait_for_element(page, self.selectors.OTP_REQUIRED_INDICATOR, timeout=3000):
                logger.info("OTP required indicator detected")
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error checking OTP requirement: {e}")
            return False
    
    def fetch_otp(self, team_id: int, phone_number: Optional[str] = None, user_id: Optional[int] = None) -> Optional[str]:
        """
        Fetch OTP from OTP service
        Returns OTP code or None if failed
        
        Args:
            team_id: Team ID (preferred)
            phone_number: Phone number for OTP
            user_id: User ID (for backward compatibility, treated as team_id)
        """
        # Backward compatibility: use user_id as team_id if team_id not provided
        if team_id is None and user_id is not None:
            team_id = user_id
            
        if not self.otp_service:
            logger.error("OTP service not configured")
            return None
        
        try:
            # Wait a bit for OTP to arrive
            time.sleep(2)
            
            # Fetch OTP from service (adjust based on your OTP service implementation)
            otp = self.otp_service.get_otp(team_id=team_id, phone_number=phone_number)
            
            if otp:
                logger.info(f"OTP fetched successfully: {otp[:2]}***")
                return otp
            else:
                logger.warning("OTP not found")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching OTP: {e}")
            return None
    
    def enter_otp(self, page: Page, otp: str) -> bool:
        """
        Enter OTP code on the page
        Returns True if successful, False otherwise
        """
        try:
            # Wait for OTP input field
            if not wait_for_element(page, self.selectors.OTP_INPUT, timeout=10000):
                logger.error("OTP input field not found")
                return False
            
            # Enter OTP
            page.fill(self.selectors.OTP_INPUT, otp)
            logger.info("OTP entered")
            
            # Submit OTP
            if wait_for_element(page, self.selectors.OTP_SUBMIT_BUTTON, timeout=5000):
                page.click(self.selectors.OTP_SUBMIT_BUTTON)
                logger.info("OTP submitted")
                
                # Wait for navigation/response
                time.sleep(2)
                return True
            else:
                # Try pressing Enter
                page.press(self.selectors.OTP_INPUT, 'Enter')
                logger.info("OTP submitted via Enter key")
                time.sleep(2)
                return True
                
        except Exception as e:
            logger.error(f"Error entering OTP: {e}")
            return False
