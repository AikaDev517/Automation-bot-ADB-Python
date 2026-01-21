"""
Unsafe Mode Rule

Faster execution mode.
Less strict validation.
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)


class UnsafeModeRule:
    """Unsafe mode rule - faster execution"""
    
    def __init__(self, max_amount: float = 50000.0):
        """
        Initialize unsafe mode rule.
        
        Args:
            max_amount: Maximum amount allowed in unsafe mode
        """
        self.max_amount = max_amount
    
    def check(self, team_id: int, amount: float) -> Dict[str, any]:
        """
        Check if transaction is allowed in unsafe mode.
        
        Args:
            team_id: Team ID
            amount: Transaction amount
            
        Returns:
            Dict with allowed and reason
        """
        if amount > self.max_amount:
            return {
                'allowed': False,
                'reason': f'Amount {amount} exceeds unsafe mode limit of {self.max_amount}'
            }
        
        return {
            'allowed': True,
            'reason': None
        }
