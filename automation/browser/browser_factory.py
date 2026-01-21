from playwright.sync_api import sync_playwright, Browser, BrowserContext
from typing import Optional
import json
import os


class BrowserFactory:
    """Factory for creating and managing browser instances"""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.playwright = None
        self.browser: Optional[Browser] = None
    
    def start(self):
        """Start playwright and browser"""
        if self.playwright is None:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox'
                ]
            )
        return self.browser
    
    def create_context(self, session_data: Optional[dict] = None, cookies: Optional[list] = None) -> BrowserContext:
        """Create a browser context with optional session data and cookies"""
        if self.browser is None:
            self.start()
        
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        # Load cookies if provided
        if cookies:
            context.add_cookies(cookies)
        
        # Load session storage if provided
        if session_data:
            page = context.new_page()
            for key, value in session_data.items():
                page.evaluate(f"sessionStorage.setItem('{key}', '{value}')")
            page.close()
        
        return context
    
    def stop(self):
        """Stop browser and playwright"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
            self.playwright = None
            self.browser = None
