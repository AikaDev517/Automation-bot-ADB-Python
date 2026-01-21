"""
Amount Check Rule

Validates transaction amounts.
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


class AmountCheckRule:
    """Checks transaction amounts"""
    
    def __init__(self, min_amount: float = 10.0, max_amount: float = 100000.0):
        """
        Initialize amount check rule.
        
        Args:
            min_amount: Minimum allowed amount
            max_amount: Maximum allowed amount
        """
        self.min_amount = min_amount
        self.max_amount = max_amount
    
    def check(self, amount: float) -> Dict[str, any]:
        """
        Check if amount is valid.
        
        Args:
            amount: Transaction amount
            
        Returns:
            Dict with allowed and reason
        """
        if amount < self.min_amount:
            return {
                'allowed': False,
                'reason': f'Amount {amount} is below minimum of {self.min_amount}'
            }
        
        if amount > self.max_amount:
            return {
                'allowed': False,
                'reason': f'Amount {amount} exceeds maximum of {self.max_amount}'
            }
        
        return {
            'allowed': True,
            'reason': None
        }
