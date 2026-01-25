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
    
    def is_logged_in(self, dashboard_url: str = 'https://managment.io/en/admin/') -> bool:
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
        return 'https://managment.io/signin/'
    
    def is_logged_in_via_login_page(self, login_url: str) -> bool:
        """
        Check if user is logged in by navigating to login page
        If redirected away or login form not visible, user is logged in
        Returns True if logged in, False otherwise
        """
        try:
            page = self.context_manager.navigate(login_url)
            wait_for_navigation(page, timeout=10000)
            
            # Check if we're still on login page
            current_url = page.url
            if 'login' not in current_url.lower() and 'signin' not in current_url.lower() and 'sign-in' not in current_url.lower():
                # Redirected away from login page - likely logged in
                logger.info("User is logged in - redirected away from login page")
                return True
            
            # Check if login form is visible (if not, might be logged in)
            if not wait_for_element(page, self.selectors.USERNAME_INPUT, timeout=3000):
                # Login form not found - might be logged in
                logger.info("User appears to be logged in - login form not visible")
                return True
            
            # Login form is visible - not logged in
            logger.info("User is not logged in - login form visible")
            return False
            
        except Exception as e:
            logger.error(f"Error checking login status via login page: {e}")
            return False
    
    def is_logged_in_on_current_page(self, page: Page) -> bool:
        """
        Check if user is logged in on the current page without navigating
        Returns True if logged in, False otherwise
        """
        try:
            # Wait for page to stabilize
            wait_for_navigation(page, timeout=5000)
            
            # Check for dashboard indicators (logged in)
            for indicator in self.selectors.DASHBOARD_INDICATORS:
                if wait_for_element(page, indicator, timeout=2000):
                    logger.info("User is logged in - dashboard detected on current page")
                    return True
            
            # Check for login indicators (logged out)
            for indicator in self.selectors.LOGOUT_INDICATORS:
                if wait_for_element(page, indicator, timeout=2000):
                    logger.info("User is not logged in - login page detected")
                    return False
            
            # Check URL - if we're redirected away from login page, likely logged in
            current_url = page.url
            if 'login' in current_url.lower() or 'signin' in current_url.lower() or 'sign-in' in current_url.lower():
                logger.info("User is not logged in - still on login page")
                return False
            
            # If we're not on login page and can't find login indicators, assume logged in
            logger.info("User appears to be logged in - not on login page")
            return True
            
        except Exception as e:
            logger.error(f"Error checking login status on current page: {e}")
            return False
