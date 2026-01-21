"""
Rules Engine

Combines all rules.
Decides allow / block.
"""

import logging
from typing import Dict, List, Optional
from rules.safe_mode import SafeModeRule
from rules.unsafe_mode import UnsafeModeRule
from rules.duplicate_check import DuplicateCheckRule
from rules.amount_check import AmountCheckRule
from rules.limits import LimitsRule
from rules.time_gap import TimeGapRule

logger = logging.getLogger(__name__)


class RulesEngine:
    """
    Main rules engine that combines all business rules.
    Decides whether to allow or block a transaction.
    """
    
    def __init__(self, mode: str = 'safe'):
        """
        Initialize rules engine.
        
        Args:
            mode: 'safe' or 'unsafe' mode
        """
        self.mode = mode
        
        # Initialize all rules
        self.safe_mode_rule = SafeModeRule()
        self.unsafe_mode_rule = UnsafeModeRule()
        self.duplicate_check_rule = DuplicateCheckRule()
        self.amount_check_rule = AmountCheckRule()
        self.limits_rule = LimitsRule()
        self.time_gap_rule = TimeGapRule()
        
        logger.info(f"Rules engine initialized in {mode} mode")
    
    def validate_transaction(
        self,
        team_id: int,
        amount: float,
        recipient: str,
        transaction_type: str = 'withdrawal'
    ) -> Dict[str, any]:
        """
        Validate a transaction against all rules.
        
        Args:
            team_id: Team ID
            amount: Transaction amount
            recipient: Recipient identifier
            transaction_type: 'deposit' or 'withdrawal'
            
        Returns:
            Dict with:
                - allowed: True/False
                - reason: Reason if blocked
                - rules_checked: List of rules checked
        """
        result = {
            'allowed': True,
            'reason': None,
            'rules_checked': []
        }
        
        try:
            # Rule 1: Amount check
            logger.debug("Checking amount rule")
            amount_result = self.amount_check_rule.check(amount)
            result['rules_checked'].append('amount_check')
            if not amount_result['allowed']:
                result['allowed'] = False
                result['reason'] = amount_result['reason']
                return result
            
            # Rule 2: Duplicate check
            logger.debug("Checking duplicate rule")
            duplicate_result = self.duplicate_check_rule.check(team_id, amount, recipient)
            result['rules_checked'].append('duplicate_check')
            if not duplicate_result['allowed']:
                result['allowed'] = False
                result['reason'] = duplicate_result['reason']
                return result
            
            # Rule 3: Limits check
            logger.debug("Checking limits rule")
            limits_result = self.limits_rule.check(team_id, amount, transaction_type)
            result['rules_checked'].append('limits')
            if not limits_result['allowed']:
                result['allowed'] = False
                result['reason'] = limits_result['reason']
                return result
            
            # Rule 4: Time gap check
            logger.debug("Checking time gap rule")
            time_gap_result = self.time_gap_rule.check(team_id)
            result['rules_checked'].append('time_gap')
            if not time_gap_result['allowed']:
                result['allowed'] = False
                result['reason'] = time_gap_result['reason']
                return result
            
            # Rule 5: Mode-specific rules
            logger.debug(f"Checking {self.mode} mode rule")
            if self.mode == 'safe':
                mode_result = self.safe_mode_rule.check(team_id, amount)
            else:
                mode_result = self.unsafe_mode_rule.check(team_id, amount)
            
            result['rules_checked'].append(f'{self.mode}_mode')
            if not mode_result['allowed']:
                result['allowed'] = False
                result['reason'] = mode_result['reason']
                return result
            
            # All rules passed
            logger.info(f"Transaction validated successfully for team {team_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error in rules engine: {e}")
            result['allowed'] = False
            result['reason'] = f"Rules engine error: {str(e)}"
            return result
