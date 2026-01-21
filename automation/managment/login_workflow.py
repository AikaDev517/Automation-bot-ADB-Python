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
from automation.managment.login import LoginAutomation
from core.session_manager import SessionManager
from typing import Optional, Dict
import logging
import uuid

logger = logging.getLogger(__name__)


class LoginWorkflow:
    """Main login workflow orchestrator"""
    
    def __init__(
        self,
        user_id: int,
        headless: bool = True,
        otp_service=None,
        phone_number: Optional[str] = None,
        dashboard_url: str = 'https://managment.io/dashboard',
        login_url: str = 'https://managment.io/login'
    ):
        self.user_id = user_id
        self.headless = headless
        self.otp_service = otp_service
        self.phone_number = phone_number
        self.dashboard_url = dashboard_url
        self.login_url = login_url
        
        self.browser_factory = None
        self.context_manager = None
        self.login_automation = None
        self.session_id = None
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID"""
        return f"managment_{self.user_id}_{uuid.uuid4().hex[:8]}"
    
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
        self.login_automation = LoginAutomation(
            self.context_manager,
            otp_service=self.otp_service
        )
    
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
            # Generate session ID
            self.session_id = self._generate_session_id()
            logger.info(f"Starting login workflow for user {self.user_id}, session: {self.session_id}")
            
            # Step 1: Load session
            logger.info("Step 1: Loading session")
            session_data = SessionManager.load_session(self.session_id)
            
            # Step 2: Initialize browser with session data (if available)
            logger.info("Step 2: Initializing browser")
            self._initialize_browser(session_data)
            
            # Step 3: Open dashboard
            logger.info("Step 3: Opening dashboard")
            page = self.context_manager.navigate(self.dashboard_url)
            
            # Step 4: Check if logged in
            logger.info("Step 4: Checking if logged in")
            if self.login_automation.session_checker.is_logged_in(self.dashboard_url):
                logger.info("User is already logged in")
                result['status'] = 'success'
                result['session_id'] = self.session_id
                
                # Save session
                session_data = self.context_manager.save_session()
                SessionManager.save_session(
                    self.session_id,
                    session_data,
                    user_id=self.user_id
                )
                
                SessionManager.log_login_attempt(
                    self.user_id,
                    'success',
                    session_id=self.session_id
                )
                
                return result
            
            # Step 5: Get credentials
            logger.info("Step 5: Getting credentials")
            credentials = SessionManager.get_credentials(self.user_id)
            if not credentials:
                result['error'] = 'Credentials not found'
                SessionManager.log_login_attempt(
                    self.user_id,
                    'failed',
                    session_id=self.session_id,
                    error_message='Credentials not found'
                )
                return result
            
            # Step 6: Fill credentials and login
            logger.info("Step 6: Attempting login")
            login_result = self.login_automation.login(
                username=credentials['username'],
                password=credentials['password'],
                user_id=self.user_id,
                phone_number=self.phone_number,
                dashboard_url=self.dashboard_url,
                login_url=self.login_url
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
                    user_id=self.user_id
                )
                
                SessionManager.log_login_attempt(
                    self.user_id,
                    'success',
                    session_id=self.session_id,
                    otp_required=result['otp_required']
                )
            else:
                logger.error(f"Login failed: {login_result.get('error', 'Unknown error')}")
                result['error'] = login_result.get('error', 'Login failed')
                
                SessionManager.log_login_attempt(
                    self.user_id,
                    'failed',
                    session_id=self.session_id,
                    otp_required=result['otp_required'],
                    error_message=result['error']
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error in login workflow: {e}")
            result['error'] = str(e)
            
            SessionManager.log_login_attempt(
                self.user_id,
                'failed',
                session_id=self.session_id,
                error_message=str(e)
            )
            
            return result
            
        finally:
            # Cleanup
            if self.context_manager:
                self.context_manager.close()
            if self.browser_factory:
                self.browser_factory.stop()
