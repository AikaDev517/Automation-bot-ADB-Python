from automation.browser.context_manager import ContextManager
from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element, wait_for_navigation
from automation.managment.session_check import SessionChecker
from automation.managment.otp import OTPHandler
from playwright.sync_api import Page
from typing import Optional, Dict
import logging
import time

logger = logging.getLogger(__name__)


class LoginAutomation:
    """Login automation for managment.io"""
    
    def __init__(self, context_manager: ContextManager, otp_service=None):
        self.context_manager = context_manager
        self.session_checker = SessionChecker(context_manager)
        self.otp_handler = OTPHandler(context_manager, otp_service)
        self.selectors = ManagmentSelectors()
    
    def fill_credentials(self, page: Page, username: str, password: str) -> bool:
        """
        Fill login credentials on the page
        Returns True if successful, False otherwise
        """
        try:
            # Wait for username field
            if not wait_for_element(page, self.selectors.USERNAME_INPUT, timeout=10000):
                logger.error("Username input field not found")
                return False
            
            # Fill username
            page.fill(self.selectors.USERNAME_INPUT, username)
            logger.info("Username filled")
            time.sleep(0.5)
            
            # Wait for password field
            if not wait_for_element(page, self.selectors.PASSWORD_INPUT, timeout=5000):
                logger.error("Password input field not found")
                return False
            
            # Fill password
            page.fill(self.selectors.PASSWORD_INPUT, password)
            logger.info("Password filled")
            time.sleep(0.5)
            
            # Click login button
            if wait_for_element(page, self.selectors.LOGIN_BUTTON, timeout=5000):
                page.click(self.selectors.LOGIN_BUTTON)
                logger.info("Login button clicked")
                
                # Wait for response
                wait_for_navigation(page, timeout=15000)
                return True
            else:
                # Try pressing Enter
                page.press(self.selectors.PASSWORD_INPUT, 'Enter')
                logger.info("Login submitted via Enter key")
                wait_for_navigation(page, timeout=15000)
                return True
                
        except Exception as e:
            logger.error(f"Error filling credentials: {e}")
            return False
    
    def login(
        self,
        username: str,
        password: str,
        user_id: Optional[int] = None,
        phone_number: Optional[str] = None,
        dashboard_url: str = 'https://managment.io/dashboard',
        login_url: str = 'https://managment.io/login'
    ) -> Dict[str, any]:
        """
        Main login workflow
        Returns dict with status, session_data, and error message if any
        """
        result = {
            'status': 'failed',
            'session_data': None,
            'otp_required': False,
            'error': None
        }
        
        try:
            # Step 1: Open dashboard to check login status
            logger.info("Step 1: Opening dashboard to check login status")
            page = self.context_manager.navigate(dashboard_url)
            
            # Step 2: Check if already logged in
            logger.info("Step 2: Checking if already logged in")
            if self.session_checker.is_logged_in(dashboard_url):
                logger.info("Already logged in - saving session")
                result['status'] = 'success'
                result['session_data'] = self.context_manager.save_session()
                return result
            
            # Step 3: Navigate to login page
            logger.info("Step 3: Navigating to login page")
            page = self.context_manager.navigate(login_url)
            wait_for_navigation(page, timeout=10000)
            
            # Step 4: Fill credentials
            logger.info("Step 4: Filling credentials")
            if not self.fill_credentials(page, username, password):
                result['error'] = 'Failed to fill credentials'
                return result
            
            # Wait a bit for response
            time.sleep(2)
            
            # Step 5: Check if OTP is required
            logger.info("Step 5: Checking if OTP is required")
            if self.otp_handler.is_otp_required(page):
                result['otp_required'] = True
                logger.info("OTP required - fetching OTP")
                
                # Step 6: Fetch OTP
                otp = self.otp_handler.fetch_otp(user_id, phone_number)
                if not otp:
                    result['error'] = 'Failed to fetch OTP'
                    return result
                
                # Step 7: Enter OTP
                logger.info("Step 7: Entering OTP")
                if not self.otp_handler.enter_otp(page, otp):
                    result['error'] = 'Failed to enter OTP'
                    return result
                
                # Wait for navigation after OTP
                wait_for_navigation(page, timeout=15000)
                time.sleep(2)
            
            # Step 8: Verify login success
            logger.info("Step 8: Verifying login success")
            if self.session_checker.is_logged_in(dashboard_url):
                logger.info("Login successful - saving session")
                result['status'] = 'success'
                result['session_data'] = self.context_manager.save_session()
            else:
                result['error'] = 'Login verification failed'
                logger.error("Login verification failed")
            
            return result
            
        except Exception as e:
            logger.error(f"Error during login: {e}")
            result['error'] = str(e)
            return result
