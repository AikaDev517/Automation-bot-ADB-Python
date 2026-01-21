from playwright.sync_api import Page, BrowserContext
from typing import Optional
import json


class ContextManager:
    """Manages browser context and page operations"""
    
    def __init__(self, context: BrowserContext):
        self.context = context
        self.page: Optional[Page] = None
    
    def get_page(self) -> Page:
        """Get or create a page"""
        if self.page is None:
            self.page = self.context.new_page()
        return self.page
    
    def navigate(self, url: str, wait_until: str = 'networkidle'):
        """Navigate to a URL"""
        page = self.get_page()
        page.goto(url, wait_until=wait_until)
        return page
    
    def save_session(self) -> dict:
        """Save current session data (cookies and session storage)"""
        page = self.get_page()
        
        # Get cookies
        cookies = self.context.cookies()
        
        # Get session storage
        session_storage = page.evaluate("""
            () => {
                const items = {};
                for (let i = 0; i < sessionStorage.length; i++) {
                    const key = sessionStorage.key(i);
                    items[key] = sessionStorage.getItem(key);
                }
                return items;
            }
        """)
        
        return {
            'cookies': cookies,
            'session_storage': session_storage
        }
    
    def close(self):
        """Close the page and context"""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
