"""
Common automation utilities
"""

from automation.common.selectors import ManagmentSelectors
from automation.common.waits import wait_for_element, wait_for_navigation, wait_for_condition

__all__ = ['ManagmentSelectors', 'wait_for_element', 'wait_for_navigation', 'wait_for_condition']
