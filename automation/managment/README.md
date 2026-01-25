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
    team_id=1,  # Team ID (each team has its own credentials)
    headless=False,
    otp_service=None,  # Your OTP service instance
    phone_number="+1234567890"  # Optional: can be fetched from ReddyCredential
)

# Execute
result = workflow.execute()

if result['status'] == 'success':
    print(f"Login successful! Session: {result['session_id']}")
else:
    print(f"Login failed: {result['error']}")
```

### Database Setup

Before using, you need to add credentials to the database. Each team requires:
1. **Management.io credentials** (one per team)
2. **Reddy OTP credentials** (one per team, optional)

```python
from database.session import get_db
from database.models import Team, ManagementCredential, ReddyCredential

with get_db() as db:
    # Create team (if not exists)
    team = db.query(Team).filter(Team.id == 1).first()
    if not team:
        team = Team(name="Team 1", description="Example team", is_active=True)
        db.add(team)
        db.flush()  # Get team.id
    
    # Add Management.io credentials
    mgmt_cred = ManagementCredential(
        team_id=team.id,
        username='your_username',
        password='your_password',
        is_active=True
    )
    db.add(mgmt_cred)
    
    # Add Reddy OTP credentials (optional)
    reddy_cred = ReddyCredential(
        team_id=team.id,
        api_key='your_reddy_api_key',
        api_secret='your_reddy_api_secret',  # Optional
        phone_number='+1234567890',  # Optional
        is_active=True
    )
    db.add(reddy_cred)
    
    db.commit()
```

## Components

- **LoginWorkflow**: Main orchestrator that executes the complete workflow (includes login form filling, OTP handling, and session management)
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
