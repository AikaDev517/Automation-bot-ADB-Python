"""
Selectors for managment.io login page
Update these selectors based on actual website structure
"""

class ManagmentSelectors:
    """Selectors for managment.io"""
    
    # Login page selectors
    USERNAME_INPUT = 'input[name="username"], input[type="email"], input[id*="username"], input[id*="email"]'
    PASSWORD_INPUT = 'input[name="password"], input[type="password"], input[id*="password"]'
    LOGIN_BUTTON = 'button[type="submit"], button:has-text("Login"), button:has-text("Sign in"), button[id*="login"]'
    
    # OTP selectors
    OTP_INPUT = 'input[name="otp"], input[name="code"], input[type="text"][maxlength="6"], input[id*="otp"], input[id*="code"]'
    OTP_SUBMIT_BUTTON = 'button:has-text("Verify"), button:has-text("Submit"), button[type="submit"]'
    OTP_REQUIRED_INDICATOR = 'text=/OTP|verification|code/i'
    
    # Dashboard selectors (indicators that user is logged in)
    DASHBOARD_INDICATORS = [
        'text=/dashboard/i',
        'text=/welcome/i',
        '[data-testid*="dashboard"]',
        '.dashboard',
        '#dashboard'
    ]
    
    # Logout indicator (to check if logged out)
    LOGOUT_INDICATORS = [
        'text=/login/i',
        'text=/sign in/i',
        'input[name="username"]',
        'input[type="email"]'
    ]
    
    # Deposit/Withdrawal selectors
    WALLET_TYPE_SELECT = 'select[name*="wallet"], select[id*="wallet"], select[name*="type"], select[id*="type"]'
    WALLET_NUMBER_INPUT = 'input[name*="wallet"], input[id*="wallet"], input[name*="number"], input[id*="number"], input[type="tel"]'
    AMOUNT_INPUT = 'input[name*="amount"], input[id*="amount"], input[type="number"]'
    SUBMIT_BUTTON = 'button[type="submit"], button:has-text("Submit"), button:has-text("Confirm"), button[id*="submit"]'