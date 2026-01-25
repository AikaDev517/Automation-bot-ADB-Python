"""
Development Runner

Used for:
- Debugging
- Headed browser
- Manual testing

Starts all services:
- Main bot system
- API server (FastAPI)
- Web panel (Flask)
"""

import os
import sys
import logging
import threading
import time
from pathlib import Path

# Set development environment
os.environ['ENVIRONMENT'] = 'development'
os.environ['LOG_LEVEL'] = 'DEBUG'

# Ensure required directories exist
for dir_name in ['logs', 'devices', 'sessions']:
    dir_path = Path(dir_name)
    dir_path.mkdir(exist_ok=True)

# Setup detailed logging for development
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

# Suppress Flask/Werkzeug development server warnings
logging.getLogger('werkzeug').setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def run_api_server():
    """Run FastAPI server in a separate thread"""
    try:
        import uvicorn
        from pathlib import Path
        import sys
        import socket
        
        # Check if port is available
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 8000))
        sock.close()
        if result == 0:
            logger.warning("Port 8000 is already in use! API server may not start.")
        
        # Add parent directory to path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from api.main import app as api_app
        
        logger.info("Starting API server on http://0.0.0.0:8000")
        uvicorn.run(api_app, host="0.0.0.0", port=8000, log_level="info")
    except OSError as e:
        if "Address already in use" in str(e) or "address is already in use" in str(e).lower():
            logger.error(f"Port 8000 is already in use! Another process may be running.")
        else:
            logger.error(f"Error starting API server: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"Error running API server: {e}", exc_info=True)
        import traceback
        logger.error(traceback.format_exc())


def run_web_panel():
    """Run Flask web panel in a separate thread"""
    try:
        # Wait a bit for API server to start
        time.sleep(2)
        
        from pathlib import Path
        import sys
        import socket
        
        # Check if port is available
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 5000))
        sock.close()
        if result == 0:
            logger.warning("Port 5000 is already in use! Web panel may not start.")
        
        # Add parent directory to path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from web_panel.app import app as web_app
        
        # Suppress Flask development server warning
        import warnings
        warnings.filterwarnings('ignore', category=UserWarning, module='werkzeug')
        
        # Suppress werkzeug INFO level messages
        logging.getLogger('werkzeug').setLevel(logging.WARNING)
        
        logger.info("Starting Web Panel on http://0.0.0.0:5000")
        # Configure Flask to run properly in a thread
        # Suppress the development server warning by setting log level
        import logging as flask_logging
        flask_logging.getLogger('werkzeug').setLevel(flask_logging.ERROR)
        
        web_app.run(
            host='0.0.0.0', 
            port=5000, 
            debug=False, 
            use_reloader=False,
            threaded=True,
            processes=1,
            passthrough_errors=True
        )
    except OSError as e:
        if "Address already in use" in str(e) or "address is already in use" in str(e).lower():
            logger.error(f"Port 5000 is already in use! Another process may be running.")
        else:
            logger.error(f"Error starting web panel: {e}", exc_info=True)
    except Exception as e:
        logger.error(f"Error running web panel: {e}", exc_info=True)
        import traceback
        logger.error(traceback.format_exc())


def run_main_system():
    """Run the main bot system"""
    try:
        from main import main
        main()
    except KeyboardInterrupt:
        logger.info("Main system interrupted")
    except Exception as e:
        logger.error(f"Error in main system: {e}", exc_info=True)


if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("Starting Development Environment")
    logger.info("=" * 60)
    logger.info("Starting all services...")
    logger.info("- API Server: http://localhost:8000")
    logger.info("- Web Panel: http://localhost:5000")
    logger.info("- Bot System: Running")
    logger.info("=" * 60)
    
    try:
        # Initialize core app first (for database, etc.)
        from core.app import app as core_app
        if not core_app.initialize():
            logger.error("Failed to initialize application")
            sys.exit(1)
        
        # Start API server in a thread
        api_thread = threading.Thread(target=run_api_server, daemon=True, name="API-Server")
        api_thread.start()
        logger.info("API server thread started")
        
        # Start web panel in a thread
        web_thread = threading.Thread(target=run_web_panel, daemon=True, name="Web-Panel")
        web_thread.start()
        logger.info("Web panel thread started")
        
        # Give servers time to start
        logger.info("Waiting for services to initialize...")
        time.sleep(5)
        
        # Verify threads are still alive
        if not api_thread.is_alive():
            logger.error("API server thread died! Check logs for errors.")
        else:
            logger.info("[OK] API server is running")
            
        if not web_thread.is_alive():
            logger.error("Web panel thread died! Check logs for errors.")
        else:
            logger.info("[OK] Web panel is running")
        
        logger.info("=" * 60)
        logger.info("All services started successfully!")
        logger.info("Access points:")
        logger.info("  - Web Panel: http://localhost:5000")
        logger.info("  - API Server: http://localhost:8000")
        logger.info("  - API Docs: http://localhost:8000/docs")
        logger.info("=" * 60)
        
        # Run main system in main thread (this will block)
        logger.info("Starting main bot system...")
        run_main_system()
        
    except KeyboardInterrupt:
        logger.info("Shutting down all services...")
        logger.info("Development environment stopped")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
