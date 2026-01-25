"""
Web Panel Application
Flask-based web interface for managing the automation bot system
"""

import os
import logging
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from functools import wraps
import requests
from pathlib import Path
from werkzeug.security import check_password_hash, generate_password_hash
import sys
import warnings

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.session import get_db
from database.models import Admin

# Suppress Flask/Werkzeug development server warnings
logging.getLogger('werkzeug').setLevel(logging.WARNING)
warnings.filterwarnings('ignore', category=UserWarning, module='werkzeug')

logger = logging.getLogger(__name__)

# Initialize Flask app
# Get the directory where this file is located
BASE_DIR = Path(__file__).parent
app = Flask(__name__, template_folder=str(BASE_DIR / 'templates'))
app.secret_key = os.getenv('WEB_PANEL_SECRET_KEY', 'change-this-secret-key-in-production')

# API base URL - adjust if API runs on different port
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')


def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def api_request(method, endpoint, data=None, params=None):
    """Make API request to backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        response = requests.request(
            method=method,
            url=url,
            json=data,
            params=params,
            timeout=10
        )
        # Return response with status code info
        result = response.json() if response.content else {}
        result['_status_code'] = response.status_code
        return result
    except requests.exceptions.RequestException as e:
        logger.error(f"API request error: {e}")
        return {'error': str(e), '_status_code': 500}
    except Exception as e:
        logger.error(f"API request error: {e}")
        return {'error': str(e), '_status_code': 500}


@app.route('/')
@login_required
def index():
    """Redirect to dashboard"""
    return redirect(url_for('dashboard'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            return render_template('login.html', error='Username and password are required')
        
        try:
            # Check admin credentials in database
            with get_db() as db:
                admin = db.query(Admin).filter(
                    Admin.username == username,
                    Admin.is_active == True
                ).first()
                
                if admin and check_password_hash(admin.password_hash, password):
                    # Update last login
                    from datetime import datetime
                    admin.last_login = datetime.utcnow()
                    db.commit()
                    
                    # Set session
                    session['user_id'] = admin.id
                    session['username'] = admin.username
                    session['is_super_admin'] = admin.is_super_admin
                    
                    logger.info(f"Admin {username} logged in successfully")
                    return redirect(url_for('dashboard'))
                else:
                    logger.warning(f"Failed login attempt for username: {username}")
                    return render_template('login.html', error='Invalid username or password')
        except Exception as e:
            logger.error(f"Error during login: {e}", exc_info=True)
            return render_template('login.html', error='An error occurred during login. Please try again.')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard page"""
    # Get stats from API
    stats = api_request('GET', '/api/stats') or {}
    
    return render_template('dashboard.html', stats=stats)


@app.route('/devices')
@login_required
def devices():
    """Devices management page"""
    devices_data = api_request('GET', '/api/devices') or {}
    return render_template('devices.html', devices=devices_data.get('devices', []))


@app.route('/teams')
@login_required
def teams():
    """Teams management page"""
    teams_data = api_request('GET', '/api/teams') or {}
    return render_template('teams.html', teams=teams_data.get('teams', []))


@app.route('/wallets')
@login_required
def wallets():
    """Wallets management page"""
    wallets_data = api_request('GET', '/api/wallets') or {}
    return render_template('wallets.html', wallets=wallets_data.get('wallets', []))


@app.route('/logs')
@login_required
def logs():
    """Logs viewing page"""
    log_type = request.args.get('type', 'system')
    logs_data = api_request('GET', f'/api/logs?type={log_type}') or {}
    return render_template('logs.html', logs=logs_data.get('logs', []), log_type=log_type)


# API proxy routes
@app.route('/api/<path:endpoint>', methods=['GET', 'POST', 'PUT', 'DELETE'])
@login_required
def api_proxy(endpoint):
    """Proxy API requests"""
    import json
    
    method = request.method
    data = None
    
    # Handle JSON data - check content-type header explicitly
    content_type = request.content_type or ''
    
    if method in ['POST', 'PUT', 'PATCH']:
        # Try multiple ways to get JSON data
        if 'application/json' in content_type:
            try:
                data = request.get_json(force=True)  # force=True to parse even if content-type is slightly off
            except Exception as e:
                logger.warning(f"Failed to parse JSON with get_json(force=True): {e}")
                # Try to parse raw data
                try:
                    raw_data = request.get_data(as_text=True)
                    if raw_data:
                        data = json.loads(raw_data)
                except Exception as e2:
                    logger.warning(f"Failed to parse JSON from raw data: {e2}")
                    data = None
        elif request.is_json:
            data = request.get_json()
        else:
            # Last resort: try to parse as JSON anyway
            try:
                raw_data = request.get_data(as_text=True)
                if raw_data:
                    data = json.loads(raw_data)
            except:
                pass
    
    params = request.args.to_dict()
    
    # Log for debugging
    if method in ['POST', 'PUT', 'PATCH']:
        logger.debug(f"{method} request to /api/{endpoint}, Content-Type: {content_type}, Data: {data}")
        if data is None:
            logger.warning(f"{method} request to /api/{endpoint} has no data. Content-Type: {content_type}, Raw data length: {len(request.get_data())}")
    
    result = api_request(method, f'/api/{endpoint}', data=data, params=params)
    status_code = result.pop('_status_code', 200)
    
    # Return proper status code for errors
    if status_code >= 400:
        return jsonify(result), status_code
    return jsonify(result)


if __name__ == '__main__':
    # Initialize core app for database access (if not already initialized)
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.app import app as core_app
    if not core_app.initialized:
        core_app.initialize()
    
    # Run Flask app
    logger.info("Web panel starting on http://0.0.0.0:5000")
    logger.info("Make sure the API server is running on http://localhost:8000")
    app.run(host='0.0.0.0', port=5000, debug=True)
