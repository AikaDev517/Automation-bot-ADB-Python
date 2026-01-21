# Managment.io Login Automation

This module provides automated login functionality for managment.io with session management, OTP handling, and MySQL database integration.

## Workflow

```
Start
 ↓
Load session
 ↓
Open dashboard
 ↓
Logged in? ── YES → Done
      │
      NO
      ↓
Fill credentials
 ↓
OTP required?
 │        │
NO       YES
 ↓         ↓
Done   Fetch OTP
          ↓
       Enter OTP
          ↓
        Done
```

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirment.txt
   playwright install chromium
   ```

2. **Configure database:**
   - Update `database/session.py` with your MySQL connection string
   - Run database initialization:
     ```bash
     python database/init_db.py
     ```

3. **Configure OTP service (optional):**
   - Implement `OTPServiceBase` interface in `services/otp/`
   - Pass your OTP service instance to `LoginWorkflow`

## Usage

### Basic Usage

```python
from automation.managment.login_workflow import LoginWorkflow

# Create workflow
workflow = LoginWorkflow(
    user_id=1,
    headless=False,
    otp_service=None,  # Your OTP service instance
    phone_number="+1234567890"
)

# Execute
result = workflow.execute()

if result['status'] == 'success':
    print(f"Login successful! Session: {result['session_id']}")
else:
    print(f"Login failed: {result['error']}")
```

### Database Setup

Before using, you need to add credentials to the database:

```python
from database.session import get_db
from database.models import Credential

with get_db() as db:
    credential = Credential(
        user_id=1,
        username='your_username',
        password='your_password',
        platform='managment.io',
        is_active=True
    )
    db.add(credential)
    db.commit()
```

## Components

- **LoginWorkflow**: Main orchestrator that executes the complete workflow
- **LoginAutomation**: Handles login form filling and submission
- **SessionChecker**: Checks if user is already logged in
- **OTPHandler**: Handles OTP fetching and input
- **SessionManager**: Manages session storage in MySQL database

## Configuration

Update selectors in `automation/common/selectors.py` based on the actual managment.io website structure.

Update URLs in `LoginWorkflow` initialization:
- `dashboard_url`: Dashboard URL to check login status
- `login_url`: Login page URL

## Notes

- Sessions are automatically saved to MySQL database
- Login attempts are logged for tracking
- OTP service integration is optional but recommended for production use
- Make sure to update selectors to match the actual website structure
