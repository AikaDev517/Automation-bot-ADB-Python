"""
Duplicate Check Rule

Prevents duplicate transactions.
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta
from database.session import get_db
from database.models import Transaction  # Will need to add this model

logger = logging.getLogger(__name__)


class DuplicateCheckRule:
    """Checks for duplicate transactions"""
    
    def __init__(self, time_window_minutes: int = 5):
        """
        Initialize duplicate check rule.
        
        Args:
            time_window_minutes: Time window to check for duplicates
        """
        self.time_window_minutes = time_window_minutes
    
    def check(self, team_id: int, amount: float, recipient: str) -> Dict[str, any]:
        """
        Check if this transaction is a duplicate.
        
        Args:
            team_id: Team ID
            amount: Transaction amount
            recipient: Recipient identifier
            
        Returns:
            Dict with allowed and reason
        """
        try:
            time_threshold = datetime.utcnow() - timedelta(minutes=self.time_window_minutes)
            
            with get_db() as db:
                # TODO: Add Transaction model to database/models.py
                # Check for recent duplicate transactions
                # duplicates = db.query(Transaction).filter(
                #     Transaction.team_id == team_id,
                #     Transaction.amount == amount,
                #     Transaction.recipient == recipient,
                #     Transaction.created_at >= time_threshold
                # ).count()
                
                # Placeholder - always allow for now
                logger.debug(f"Duplicate check for team {team_id}, amount {amount}, recipient {recipient}")
                return {
                    'allowed': True,
                    'reason': None
                }
                
        except Exception as e:
            logger.error(f"Error in duplicate check: {e}")
            # On error, allow (fail open)
            return {
                'allowed': True,
                'reason': None
            }
