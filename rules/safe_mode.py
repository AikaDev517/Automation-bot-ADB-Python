"""
Safe Mode Rule

Conservative execution mode.
More strict validation.
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


class SafeModeRule:
    """Safe mode rule - conservative execution"""
    
    def __init__(self, max_amount: float = 5000.0):
        """
        Initialize safe mode rule.
        
        Args:
            max_amount: Maximum amount allowed in safe mode
        """
        self.max_amount = max_amount
    
    def check(self, team_id: int, amount: float) -> Dict[str, any]:
        """
        Check if transaction is allowed in safe mode.
        
        Args:
            team_id: Team ID
            amount: Transaction amount
            
        Returns:
            Dict with allowed and reason
        """
        if amount > self.max_amount:
            return {
                'allowed': False,
                'reason': f'Amount {amount} exceeds safe mode limit of {self.max_amount}'
            }
        
        return {
            'allowed': True,
            'reason': None
        }
