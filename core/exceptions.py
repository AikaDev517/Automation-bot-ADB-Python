"""
Custom exception classes for the automation system
"""


class AutomationException(Exception):
    """Base exception for all automation errors"""
    pass


class WalletException(AutomationException):
    """Exception related to wallet operations"""
    pass


class DeviceException(AutomationException):
    """Exception related to device operations"""
    pass


class SessionException(AutomationException):
    """Exception related to session management"""
    pass


class LoginException(AutomationException):
    """Exception related to login operations"""
    pass


class OTPException(AutomationException):
    """Exception related to OTP operations"""
    pass


class RuleException(AutomationException):
    """Exception related to business rules"""
    pass


class LockException(AutomationException):
    """Exception related to resource locking"""
    pass
