"""
Withdrawal Automation for managment.io

Handles the withdrawal flow automation.
"""

import logging
from automation.browser.context_manager import ContextManager
from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element, wait_for_navigation
from typing import Dict, Optional
import time

logger = logging.getLogger(__name__)


class WithdrawalAutomation:
    """Handles withdrawal operations on managment.io"""
    
    def __init__(self, context_manager: ContextManager):
        self.context_manager = context_manager
        self.selectors = ManagmentSelectors()
    
    def initiate_withdrawal(
        self,
        amount: float,
        wallet_type: str,
        wallet_number: str,
        pin: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Initiate a withdrawal transaction.
        
        Args:
            amount: Withdrawal amount
            wallet_type: Wallet type (bkash, upay, rocket, uddokta)
            wallet_number: Wallet phone number
            pin: Wallet PIN (if required)
            
        Returns:
            Dict with status, transaction_id, and error if any
        """
        result = {
            'status': 'failed',
            'transaction_id': None,
            'error': None
        }
        
        try:
            logger.info(f"Initiating withdrawal: {amount} via {wallet_type}")
            
            # Navigate to withdrawal page
            page = self.context_manager.navigate('https://managment.io/withdrawal')
            wait_for_navigation(page, timeout=10000)
            
            # Fill withdrawal form
            # TODO: Implement actual selectors and form filling
            # This is a placeholder structure
            
            # Select wallet type
            if not wait_for_element(page, self.selectors.WALLET_TYPE_SELECT, timeout=5000):
                result['error'] = 'Wallet type selector not found'
                return result
            
            page.select_option(self.selectors.WALLET_TYPE_SELECT, wallet_type)
            time.sleep(1)
            
            # Enter wallet number
            if not wait_for_element(page, self.selectors.WALLET_NUMBER_INPUT, timeout=5000):
                result['error'] = 'Wallet number input not found'
                return result
            
            page.fill(self.selectors.WALLET_NUMBER_INPUT, wallet_number)
            time.sleep(0.5)
            
            # Enter amount
            if not wait_for_element(page, self.selectors.AMOUNT_INPUT, timeout=5000):
                result['error'] = 'Amount input not found'
                return result
            
            page.fill(self.selectors.AMOUNT_INPUT, str(amount))
            time.sleep(0.5)
            
            # Submit withdrawal
            if wait_for_element(page, self.selectors.SUBMIT_BUTTON, timeout=5000):
                page.click(self.selectors.SUBMIT_BUTTON)
                wait_for_navigation(page, timeout=15000)
            else:
                result['error'] = 'Submit button not found'
                return result
            
            # Wait for confirmation
            time.sleep(2)
            
            # Extract transaction ID
            # TODO: Implement transaction ID extraction
            transaction_id = self._extract_transaction_id(page)
            
            if transaction_id:
                result['status'] = 'success'
                result['transaction_id'] = transaction_id
                logger.info(f"Withdrawal successful: {transaction_id}")
            else:
                result['error'] = 'Could not extract transaction ID'
            
            return result
            
        except Exception as e:
            logger.error(f"Error in withdrawal automation: {e}")
            result['error'] = str(e)
            return result
    
    def _extract_transaction_id(self, page) -> Optional[str]:
        """Extract transaction ID from the page"""
        # TODO: Implement actual transaction ID extraction
        # This is a placeholder
        try:
            # Look for transaction ID in various possible locations
            # transaction_id = page.locator('.transaction-id').text_content()
            # return transaction_id.strip() if transaction_id else None
            return None
        except Exception as e:
            logger.error(f"Error extracting transaction ID: {e}")
            return None
