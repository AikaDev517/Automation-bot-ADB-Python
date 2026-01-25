# Web Panel

Web-based management interface for the Automation Bot system.

## Features

- **Dashboard**: Overview of system status, active teams, devices, and running bots
- **Devices Management**: View and manage connected Android devices via ADB
- **Teams Management**: Create, edit, and manage bot teams
- **Wallets Management**: Monitor wallet balances and status
- **Logs Viewer**: View system logs in real-time with filtering

## Setup

1. Install dependencies:
```bash
pip install flask requests
```

2. Make sure the API server is running (see main README)

3. Configure the API base URL in `web_panel/app.py` or set `API_BASE_URL` environment variable

4. Set a secret key for sessions:
```bash
export WEB_PANEL_SECRET_KEY="your-secret-key-here"
```

## Running

### Development Mode

```bash
python web_panel/app.py
```

The web panel will be available at `http://localhost:5000`

### Production Mode

Use a production WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_panel.app:app
```

## Usage

1. Navigate to `http://localhost:5000`
2. Login with any credentials (authentication is basic - implement proper auth for production)
3. Use the sidebar to navigate between sections:
   - **Dashboard**: System overview
   - **Devices**: Manage Android devices
   - **Teams**: Manage bot teams
   - **Wallets**: View wallet information
   - **Logs**: View system logs

## API Integration

The web panel communicates with the FastAPI backend at `http://localhost:8000` by default. Make sure the API server is running before using the web panel.

## Security Notes

⚠️ **Important**: The current authentication is basic and accepts any credentials. For production use:

1. Implement proper user authentication
2. Use secure session management
3. Add CSRF protection
4. Use HTTPS
5. Implement proper authorization/role-based access control

## Architecture

- **Frontend**: Flask with Jinja2 templates, Bootstrap 5, jQuery
- **Backend API**: FastAPI (separate service)
- **Communication**: HTTP REST API calls from Flask to FastAPI
