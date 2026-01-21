"""
Limits Rule

Daily / monthly limits.
"""

import logging
from typing import Dict
from datetime import datetime, timedelta
from database.session import get_db
from database.models import Transaction  # Will need to add this model

logger = logging.getLogger(__name__)


class LimitsRule:
    """Checks daily and monthly limits"""
    
    def __init__(
        self,
        daily_limit: float = 100000.0,
        monthly_limit: float = 2000000.0
    ):
        """
        Initialize limits rule.
        
        Args:
            daily_limit: Maximum daily transaction amount
            monthly_limit: Maximum monthly transaction amount
        """
        self.daily_limit = daily_limit
        self.monthly_limit = monthly_limit
    
    def check(
        self,
        team_id: int,
        amount: float,
        transaction_type: str = 'withdrawal'
    ) -> Dict[str, any]:
        """
        Check if transaction is within limits.
        
        Args:
            team_id: Team ID
            amount: Transaction amount
            transaction_type: 'deposit' or 'withdrawal'
            
        Returns:
            Dict with allowed and reason
        """
        try:
            # Get today's start
            today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            
            # Get month's start
            month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            with get_db() as db:
                # TODO: Add Transaction model
                # Calculate daily total
                # daily_total = db.query(
                #     func.sum(Transaction.amount)
                # ).filter(
                #     Transaction.team_id == team_id,
                #     Transaction.transaction_type == transaction_type,
                #     Transaction.created_at >= today_start
                # ).scalar() or 0.0
                
                # Calculate monthly total
                # monthly_total = db.query(
                #     func.sum(Transaction.amount)
                # ).filter(
                #     Transaction.team_id == team_id,
                #     Transaction.transaction_type == transaction_type,
                #     Transaction.created_at >= month_start
                # ).scalar() or 0.0
                
                # Placeholder - always allow for now
                logger.debug(f"Limits check for team {team_id}, amount {amount}")
                
                # Check daily limit
                # if daily_total + amount > self.daily_limit:
                #     return {
                #         'allowed': False,
                #         'reason': f'Daily limit exceeded: {daily_total + amount} > {self.daily_limit}'
                #     }
                
                # Check monthly limit
                # if monthly_total + amount > self.monthly_limit:
                #     return {
                #         'allowed': False,
                #         'reason': f'Monthly limit exceeded: {monthly_total + amount} > {self.monthly_limit}'
                #     }
                
                return {
                    'allowed': True,
                    'reason': None
                }
                
        except Exception as e:
            logger.error(f"Error in limits check: {e}")
            # On error, allow (fail open)
            return {
                'allowed': True,
                'reason': None
            }
