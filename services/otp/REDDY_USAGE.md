# How to Get OTP Code from Reddy

This guide explains how to configure and use the Reddy client to fetch confirmation codes from Reddy chat.

## Overview

The `ReddyClient` fetches confirmation codes from the Reddy chat interface at `https://web.reddy.team/#/chat/1110915`. It:
1. Opens the chat URL in a browser
2. Monitors chat messages for confirmation codes (4-6 digits)
3. Returns the code when found

## Setup

### Option 1: Use Default Chat URL

```python
from services.otp.reddy_client import ReddyClient

# Create Reddy client with default chat URL
reddy_client = ReddyClient(
    chat_url='https://web.reddy.team/#/chat/1110915',
    headless=True  # Set to False to see browser
)

# Use in LoginWorkflow
from automation.managment.login_workflow import LoginWorkflow

workflow = LoginWorkflow(
    team_id=1,
    otp_service=reddy_client,
    headless=True
)
```

### Option 2: Configure Per Team (Recommended)

Update `bot_manager.py` to fetch Reddy credentials from database:

```python
from services.otp.reddy_client import ReddyClient
from database.session import get_db
from database.models import ReddyCredential

# In _run_bot method:
with get_db() as db:
    reddy_cred = db.query(ReddyCredential).filter(
        ReddyCredential.team_id == team_id,
        ReddyCredential.is_active == True
    ).first()
    
    otp_service = None
    phone_number = None
    
    if reddy_cred:
        # Get chat URL (you may need to add this to ReddyCredential model)
        # For now, using default or from config
        chat_url = f'https://web.reddy.team/#/chat/{reddy_cred.api_key}'  # If api_key is chat ID
        # OR use a default URL
        chat_url = 'https://web.reddy.team/#/chat/1110915'
        
        otp_service = ReddyClient(
            chat_url=chat_url,
            headless=not is_dev
        )
        phone_number = reddy_cred.phone_number
    
    login_workflow = LoginWorkflow(
        team_id=team_id,
        headless=not is_dev,
        otp_service=otp_service,
        phone_number=phone_number,
        dashboard_url='https://managment.io/en/admin/',
        login_url='https://managment.io/signin/'
    )
```

## How It Works

1. **When OTP is Required**: After login, managment.io shows a confirmation code form
2. **Reddy Client Activates**: The `ReddyClient.get_otp()` method is called
3. **Fetches from Chat**: Opens Reddy chat URL and searches for codes
4. **Returns Code**: Returns the first valid 4-6 digit code found
5. **Enters Code**: The code is automatically entered into the confirmation form

## Code Detection

The client looks for:
- **Pattern**: 4-6 digit numbers (`\b\d{4,6}\b`)
- **Context**: Numbers near keywords like "code", "confirmation", "verify", "otp"
- **Location**: In chat message elements
- **Filtering**: Excludes years (like 2024) and previously seen codes

## Timeout

Default timeout is **60 seconds**. You can customize:

```python
reddy_client = ReddyClient(
    chat_url='https://web.reddy.team/#/chat/1110915',
    headless=True
)

# When calling get_otp, specify timeout
code = reddy_client.get_otp(
    team_id=1,
    timeout=120  # Wait up to 2 minutes
)
```

## Troubleshooting

### Code Not Found

1. **Check Chat URL**: Verify the chat URL is correct for your team
2. **Check Timing**: Make sure you're checking after the code is sent
3. **Increase Timeout**: Try increasing the timeout value
4. **Check Browser**: Set `headless=False` to see what's happening
5. **Check Selectors**: The chat interface might have changed - update selectors in `reddy_client.py`

### Multiple Codes Found

The client returns the **most recent** code found. If multiple codes appear, it will:
1. Skip codes it has already seen
2. Prefer codes near keywords like "confirmation" or "code"
3. Return the last valid code found

## Alternative: Using Reddy API

If Reddy provides an API, you can create a custom client:

```python
from services.otp.otp_service_base import OTPServiceBase
import requests

class ReddyAPIClient(OTPServiceBase):
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = 'https://api.reddy.team'  # Example
    
    def get_otp(self, team_id: int, phone_number: Optional[str] = None, timeout: int = 60, user_id: Optional[int] = None) -> Optional[str]:
        # Make API call to get OTP
        response = requests.get(
            f'{self.base_url}/otp',
            headers={'Authorization': f'Bearer {self.api_key}'},
            params={'team_id': team_id, 'timeout': timeout}
        )
        if response.status_code == 200:
            return response.json().get('code')
        return None
```

## Database Setup

Make sure you have Reddy credentials in the database:

```python
from database.session import get_db
from database.models import Team, ReddyCredential

with get_db() as db:
    # Get or create team
    team = db.query(Team).filter(Team.id == 1).first()
    
    # Add Reddy credential
    reddy_cred = ReddyCredential(
        team_id=team.id,
        api_key='1110915',  # Chat ID or API key
        api_secret=None,  # If needed
        phone_number='+1234567890',  # Optional
        is_active=True
    )
    db.add(reddy_cred)
    db.commit()
```
