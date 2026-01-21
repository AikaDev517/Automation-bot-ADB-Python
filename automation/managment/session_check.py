from automation.browser.context_manager import ContextManager
from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element, wait_for_navigation
from playwright.sync_api import Page
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class SessionChecker:
    """Checks if user is logged in to managment.io"""
    
    def __init__(self, context_manager: ContextManager):
        self.context_manager = context_manager
        self.selectors = ManagmentSelectors()
    
    def is_logged_in(self, dashboard_url: str = 'https://managment.io/dashboard') -> bool:
        """
        Check if user is logged in by navigating to dashboard
        Returns True if logged in, False otherwise
        """
        try:
            page = self.context_manager.navigate(dashboard_url)
            
            # Wait for page to load
            wait_for_navigation(page, timeout=10000)
            
            # Check for dashboard indicators (logged in)
            for indicator in self.selectors.DASHBOARD_INDICATORS:
                if wait_for_element(page, indicator, timeout=3000):
                    logger.info("User is logged in - dashboard detected")
                    return True
            
            # Check for login indicators (logged out)
            for indicator in self.selectors.LOGOUT_INDICATORS:
                if wait_for_element(page, indicator, timeout=3000):
                    logger.info("User is not logged in - login page detected")
                    return False
            
            # If we can't determine, check URL
            current_url = page.url
            if 'login' in current_url.lower() or 'signin' in current_url.lower():
                logger.info("User is not logged in - redirected to login page")
                return False
            
            # Default: assume logged in if we're on dashboard URL
            if 'dashboard' in current_url.lower():
                logger.info("User appears to be logged in - on dashboard URL")
                return True
            
            logger.warning("Could not determine login status")
            return False
            
        except Exception as e:
            logger.error(f"Error checking login status: {e}")
            return False
    
    def get_login_page_url(self) -> str:
        """Get the login page URL"""
        return 'https://managment.io/login'
