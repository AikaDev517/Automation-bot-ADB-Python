"""
Example usage of the managment.io login automation workflow

This demonstrates how to use the LoginWorkflow class to automate login.
"""

from automation.managment.login_workflow import LoginWorkflow
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def example_login():
    """Example: Login to managment.io"""
    
    # User ID (should match your database)
    user_id = 1
    
    # Phone number for OTP (if required)
    phone_number = "+1234567890"
    
    # OTP service (implement your OTP service here)
    # otp_service = YourOTPService()
    otp_service = None  # Set to None if not using OTP service
    
    # Create workflow instance
    workflow = LoginWorkflow(
        user_id=user_id,
        headless=False,  # Set to True for headless mode
        otp_service=otp_service,
        phone_number=phone_number,
        dashboard_url='https://managment.io/dashboard',
        login_url='https://managment.io/login'
    )
    
    # Execute workflow
    result = workflow.execute()
    
    # Check result
    if result['status'] == 'success':
        print(f"✅ Login successful!")
        print(f"Session ID: {result['session_id']}")
        if result.get('otp_required'):
            print("OTP was required and handled")
    else:
        print(f"❌ Login failed: {result.get('error', 'Unknown error')}")
    
    return result


if __name__ == '__main__':
    example_login()
