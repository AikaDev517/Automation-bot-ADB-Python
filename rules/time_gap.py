"""
Time Gap Rule

Delay rules between transactions.
"""

import logging
from typing import Dict
from datetime import datetime, timedelta
from database.session import get_db
from database.models import Transaction  # Will need to add this model

logger = logging.getLogger(__name__)


class TimeGapRule:
    """Checks time gaps between transactions"""
    
    def __init__(self, min_gap_seconds: int = 30):
        """
        Initialize time gap rule.
        
        Args:
            min_gap_seconds: Minimum seconds between transactions
        """
        self.min_gap_seconds = min_gap_seconds
    
    def check(self, team_id: int) -> Dict[str, any]:
        """
        Check if enough time has passed since last transaction.
        
        Args:
            team_id: Team ID
            
        Returns:
            Dict with allowed and reason
        """
        try:
            time_threshold = datetime.utcnow() - timedelta(seconds=self.min_gap_seconds)
            
            with get_db() as db:
                # TODO: Add Transaction model
                # Check for recent transactions
                # recent_transaction = db.query(Transaction).filter(
                #     Transaction.team_id == team_id,
                #     Transaction.created_at >= time_threshold
                # ).order_by(Transaction.created_at.desc()).first()
                
                # if recent_transaction:
                #     time_since_last = (datetime.utcnow() - recent_transaction.created_at).total_seconds()
                #     if time_since_last < self.min_gap_seconds:
                #         return {
                #             'allowed': False,
                #             'reason': f'Time gap too short: {time_since_last}s < {self.min_gap_seconds}s'
                #         }
                
                # Placeholder - always allow for now
                logger.debug(f"Time gap check for team {team_id}")
                return {
                    'allowed': True,
                    'reason': None
                }
                
        except Exception as e:
            logger.error(f"Error in time gap check: {e}")
            # On error, allow (fail open)
            return {
                'allowed': True,
                'reason': None
            }
