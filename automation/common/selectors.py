"""
Selectors for managment.io login page
Update these selectors based on actual website structure
"""

class ManagmentSelectors:
    """Selectors for managment.io"""
    
    # Login page selectors
    USERNAME_INPUT = 'input[placeholder="Enter username"], input[type="text"].form-control, input[name="username"], input[type="email"], input[id*="username"], input[id*="email"]'
    PASSWORD_INPUT = 'input[placeholder="Enter password"], input[type="password"].form-control, input[name="password"], input[type="password"], input[id*="password"]'
    LOGIN_BUTTON = 'button[type="submit"]:has-text("Log in"), button[type="submit"], button:has-text("Login"), button:has-text("Sign in"), button[id*="login"]'
    
    # OTP/Confirmation code selectors
    OTP_INPUT = 'input[placeholder="Enter confirmation code"], input[placeholder*="confirmation"], input[name="otp"], input[name="code"], input[type="text"][maxlength="6"], input[id*="otp"], input[id*="code"]'
    OTP_SUBMIT_BUTTON = 'button:has-text("Send"), button:has-text("Verify"), button:has-text("Submit"), button[type="submit"]'
    OTP_REQUIRED_INDICATOR = 'text=/OTP|verification|code|confirmation/i'
    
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