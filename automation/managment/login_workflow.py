"""
Main login workflow orchestrator for managment.io
Implements the complete workflow as specified:
1. Load session
2. Open dashboard
3. Check if logged in
4. If not, fill credentials
5. Handle OTP if required
6. Save session
"""

from automation.browser.browser_factory import BrowserFactory
from automation.browser.context_manager import ContextManager
from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element, wait_for_navigation
from automation.managment.session_check import SessionChecker
from automation.managment.otp import OTPHandler
from core.session_manager import SessionManager
from playwright.sync_api import Page
from typing import Optional, Dict
import logging
import uuid
import time

logger = logging.getLogger(__name__)


class LoginWorkflow:
    """Main login workflow orchestrator for managment.io"""
    
    def __init__(
        self,
        team_id: int,
        headless: bool = True,
        otp_service=None,
        phone_number: Optional[str] = None,
        dashboard_url: str = 'https://managment.io/en/admin/',
        login_url: str = 'https://managment.io/signin/',
        user_id: Optional[int] = None  # Backward compatibility - treated as team_id
    ):
        # Backward compatibility: use user_id as team_id if team_id not provided
        if team_id is None and user_id is not None:
            team_id = user_id
        
        self.team_id = team_id
        self.headless = headless
        self.otp_service = otp_service
        self.phone_number = phone_number
        self.dashboard_url = dashboard_url
        self.login_url = login_url
        
        self.browser_factory = None
        self.context_manager = None
        self.session_checker = None
        self.otp_handler = None
        self.selectors = ManagmentSelectors()
        self.session_id = None
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID"""
        return f"managment_{self.team_id}_{uuid.uuid4().hex[:8]}"
    
    def _initialize_browser(self, session_data: Optional[Dict] = None):
        """Initialize browser and context with optional session data"""
        self.browser_factory = BrowserFactory(headless=self.headless)
        self.browser_factory.start()
        
        cookies = session_data.get('cookies', []) if session_data else None
        session_storage = session_data.get('session_storage', {}) if session_data else None
        
        context = self.browser_factory.create_context(
            session_data=session_storage,
            cookies=cookies
        )
        
        self.context_manager = ContextManager(context)
        self.session_checker = SessionChecker(self.context_manager)
        self.otp_handler = OTPHandler(self.context_manager, self.otp_service)
    
    def _fill_credentials(self, page: Page, username: str, password: str) -> bool:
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
                
                # Wait for response (but don't force navigation to dashboard)
                # Just wait for the page to process the login
                time.sleep(2)  # Wait for initial response
                wait_for_navigation(page, timeout=10000)  # Wait for any navigation that happens naturally
                return True
            else:
                # Try pressing Enter
                page.press(self.selectors.PASSWORD_INPUT, 'Enter')
                logger.info("Login submitted via Enter key")
                time.sleep(2)  # Wait for initial response
                wait_for_navigation(page, timeout=10000)  # Wait for any navigation that happens naturally
                return True
                
        except Exception as e:
            logger.error(f"Error filling credentials: {e}")
            return False
    
    def _perform_login(
        self,
        username: str,
        password: str,
        phone_number: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Perform the actual login (fill credentials, handle OTP)
        Returns dict with status, session_data, and error message if any
        """
        result = {
            'status': 'failed',
            'session_data': None,
            'otp_required': False,
            'error': None
        }
        
        try:
            # Step 1: Navigate directly to login page
            logger.info("Navigating to login page")
            page = self.context_manager.navigate(self.login_url)
            wait_for_navigation(page, timeout=10000)
            
            # Step 2: Fill credentials
            logger.info("Filling credentials")
            if not self._fill_credentials(page, username, password):
                result['error'] = 'Failed to fill credentials'
                return result
            
            # Wait a bit for response
            time.sleep(2)
            
            # Step 3: Check if OTP is required
            logger.info("Checking if OTP is required")
            if self.otp_handler.is_otp_required(page):
                result['otp_required'] = True
                logger.info("OTP required - fetching OTP")
                
                # Step 4: Fetch OTP
                otp = self.otp_handler.fetch_otp(self.team_id, phone_number)
                if not otp:
                    result['error'] = 'Failed to fetch OTP'
                    return result
                
                # Step 5: Enter OTP
                logger.info("Entering OTP")
                if not self.otp_handler.enter_otp(page, otp):
                    result['error'] = 'Failed to enter OTP'
                    return result
                
                # Wait for navigation after OTP
                wait_for_navigation(page, timeout=15000)
                time.sleep(2)
            
            # Step 6: Verify login success on current page
            logger.info("Verifying login success on current page")
            if self.session_checker.is_logged_in_on_current_page(page):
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
    
    def execute(self) -> Dict:
        """
        Execute the complete login workflow
        Returns dict with status, session_id, and error if any
        """
        result = {
            'status': 'failed',
            'session_id': None,
            'error': None,
            'otp_required': False
        }
        
        try:
            # Step 1: Check for existing session for this team
            logger.info(f"Step 1: Checking for existing session for team {self.team_id}")
            existing_session_id = SessionManager.get_existing_session_id(team_id=self.team_id)
            
            if existing_session_id:
                # Use existing session ID
                self.session_id = existing_session_id
                logger.info(f"Using existing session: {self.session_id}")
            else:
                # Generate new session ID
                self.session_id = self._generate_session_id()
                logger.info(f"Generating new session: {self.session_id}")
            
            logger.info(f"Starting login workflow for team {self.team_id}, session: {self.session_id}")
            
            # Step 2: Load session data (if existing session found)
            logger.info("Step 2: Loading session data")
            session_data = SessionManager.load_session(self.session_id)
            
            # Step 3: Initialize browser with session data (if available)
            logger.info("Step 3: Initializing browser")
            self._initialize_browser(session_data)
            
            # Step 4: Check if already logged in (by checking login page, no dashboard navigation)
            logger.info("Step 4: Checking if already logged in")
            if self.session_checker.is_logged_in_via_login_page(self.login_url):
                logger.info("Team is already logged in")
                result['status'] = 'success'
                result['session_id'] = self.session_id
                
                # Save session
                session_data = self.context_manager.save_session()
                SessionManager.save_session(
                    self.session_id,
                    session_data,
                    team_id=self.team_id
                )
                
                SessionManager.log_login_attempt(
                    team_id=self.team_id,
                    status='success',
                    session_id=self.session_id
                )
                
                return result
            
            # Step 5: Get credentials
            logger.info("Step 5: Getting credentials")
            credentials = SessionManager.get_credentials(team_id=self.team_id)
            if not credentials:
                result['error'] = 'Credentials not found'
                SessionManager.log_login_attempt(
                    team_id=self.team_id,
                    status='failed',
                    session_id=self.session_id,
                    error_message='Credentials not found'
                )
                return result
            
            # Step 6: Fill credentials and login
            logger.info("Step 6: Attempting login")
            login_result = self._perform_login(
                username=credentials['username'],
                password=credentials['password'],
                phone_number=self.phone_number
            )
            
            result['otp_required'] = login_result.get('otp_required', False)
            
            if login_result['status'] == 'success':
                logger.info("Login successful")
                result['status'] = 'success'
                result['session_id'] = self.session_id
                
                # Save session
                SessionManager.save_session(
                    self.session_id,
                    login_result['session_data'],
                    team_id=self.team_id
                )
                
                SessionManager.log_login_attempt(
                    team_id=self.team_id,
                    status='success',
                    session_id=self.session_id,
                    otp_required=result['otp_required']
                )
            else:
                logger.error(f"Login failed: {login_result.get('error', 'Unknown error')}")
                result['error'] = login_result.get('error', 'Login failed')
                
                SessionManager.log_login_attempt(
                    team_id=self.team_id,
                    status='failed',
                    session_id=self.session_id,
                    otp_required=result['otp_required'],
                    error_message=result['error']
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error in login workflow: {e}")
            result['error'] = str(e)
            
            SessionManager.log_login_attempt(
                team_id=self.team_id,
                status='failed',
                session_id=self.session_id,
                error_message=str(e)
            )
            
            return result
            
        finally:
            # Don't close browser - keep it open for continued use
            # Browser will be managed by the calling code (bot_manager)
            pass
