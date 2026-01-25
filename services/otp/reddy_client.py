"""
Reddy OTP Service Client
Fetches confirmation codes from Reddy chat
"""

from services.otp.otp_service_base import OTPServiceBase
from automation.browser.browser_factory import BrowserFactory
from automation.browser.context_manager import ContextManager
from automation.common.waits import wait_for_element
from typing import Optional
import logging
import time
import re
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


class ReddyClient(OTPServiceBase):
    """Reddy OTP service client - fetches codes from Reddy chat"""
    
    def __init__(
        self,
        chat_url: str = 'https://web.reddy.team/#/chat/1110915',
        headless: bool = True,
        browser_factory: Optional[BrowserFactory] = None
    ):
        """
        Initialize Reddy client
        
        Args:
            chat_url: Reddy chat URL to fetch codes from
            headless: Run browser in headless mode
            browser_factory: Optional browser factory (creates new if not provided)
        """
        self.chat_url = chat_url
        self.headless = headless
        self.browser_factory = browser_factory
        self.context_manager = None
    
    def _initialize_browser(self):
        """Initialize browser if not already initialized"""
        if self.context_manager is None:
            if self.browser_factory is None:
                self.browser_factory = BrowserFactory(headless=self.headless)
                self.browser_factory.start()
            
            context = self.browser_factory.create_context()
            self.context_manager = ContextManager(context)
    
    def get_otp(
        self,
        team_id: int,
        phone_number: Optional[str] = None,
        timeout: int = 60,
        user_id: Optional[int] = None
    ) -> Optional[str]:
        """
        Fetch confirmation code from Reddy chat
        
        Args:
            team_id: Team ID
            phone_number: Phone number (not used for Reddy chat)
            timeout: Maximum time to wait for code in seconds
            user_id: User ID (for backward compatibility)
        
        Returns:
            Confirmation code as string, or None if not found
        """
        try:
            self._initialize_browser()
            
            logger.info(f"Fetching confirmation code from Reddy chat: {self.chat_url}")
            page = self.context_manager.navigate(self.chat_url)
            
            # Wait for page to load (Reddy is a SPA, so wait for network idle)
            page.wait_for_load_state('networkidle', timeout=15000)
            time.sleep(3)  # Additional wait for chat messages to load in SPA
            
            # Look for confirmation code in chat messages
            # The code is exactly 6 digits
            code_pattern = r'\b\d{6}\b'
            
            # Try multiple selectors for chat messages (Reddy-specific)
            message_selectors = [
                '[class*="message"]',
                '[class*="Message"]',
                '[class*="chat-message"]',
                '[class*="ChatMessage"]',
                'div[role="log"] > div',  # Common chat container
                '.message-content',
                '.text-message',
                'div[class*="text"]',
                'p',
                'span'
            ]
            
            start_time = time.time()
            max_wait = timeout
            last_seen_codes = set()  # Track codes we've already seen
            
            while time.time() - start_time < max_wait:
                # Try to find messages containing codes
                for selector in message_selectors:
                    try:
                        elements = page.query_selector_all(selector)
                        for element in elements:
                            text = element.inner_text()
                            if text and len(text.strip()) > 0:
                                # Look for code pattern in text
                                matches = re.findall(code_pattern, text)
                                for match in matches:
                                    # Filter valid codes (must be exactly 6 digits)
                                    if len(match) == 6 and match not in last_seen_codes:
                                        # Check if it looks like a confirmation code
                                        # (usually standalone or with minimal context)
                                        if self._is_likely_code(text, match):
                                            logger.info(f"Found confirmation code in chat: {match[:2]}***")
                                            return match
                                        last_seen_codes.add(match)
                    except Exception as e:
                        logger.debug(f"Error checking selector {selector}: {e}")
                        continue
                
                # Also try to get all text content and search for codes
                try:
                    page_text = page.inner_text('body')
                    matches = re.findall(code_pattern, page_text)
                    if matches:
                        # Filter for exactly 6-digit codes
                        # Codes are exactly 6 digits
                        for match in reversed(matches):
                            if len(match) == 6 and match not in last_seen_codes:
                                # Check if context suggests it's a code
                                if self._is_likely_code(page_text, match):
                                    logger.info(f"Found confirmation code: {match[:2]}***")
                                    return match
                                last_seen_codes.add(match)
                except Exception as e:
                    logger.debug(f"Error getting page text: {e}")
                
                # Refresh page to get new messages
                try:
                    page.reload(wait_until='networkidle', timeout=5000)
                    time.sleep(2)
                except:
                    pass
                
                # Wait a bit before retrying
                time.sleep(2)
                logger.debug("Waiting for confirmation code in chat...")
            
            logger.warning(f"Confirmation code not found within {timeout} seconds")
            return None
            
        except Exception as e:
            logger.error(f"Error fetching confirmation code from Reddy: {e}")
            return None
    
    def _is_likely_code(self, text: str, code: str) -> bool:
        """
        Check if a number is likely a confirmation code based on context
        
        Args:
            text: Full text containing the code
            code: The code to check
        
        Returns:
            True if likely a confirmation code
        """
        # Look for keywords that suggest it's a confirmation code
        code_keywords = ['code', 'confirmation', 'verify', 'otp', 'pin', 'password']
        text_lower = text.lower()
        
        # Check if code appears near keywords
        code_index = text_lower.find(code)
        if code_index != -1:
            # Check 50 characters before and after
            context = text_lower[max(0, code_index - 50):code_index + len(code) + 50]
            for keyword in code_keywords:
                if keyword in context:
                    return True
        
        # If it's a standalone 6-digit number, it might be a code
        # Check if it's surrounded by whitespace or punctuation
        import re
        pattern = rf'[^\d]{code}[^\d]'
        if re.search(pattern, text):
            return True
        
        return False
    
    def close(self):
        """Close browser resources"""
        if self.browser_factory:
            try:
                self.browser_factory.stop()
            except Exception as e:
                logger.error(f"Error closing browser: {e}")
