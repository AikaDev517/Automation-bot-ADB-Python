"""
Run Web Panel
Starts the Flask web panel server
"""

import logging
import sys
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

# Suppress Flask/Werkzeug development server warnings
logging.getLogger('werkzeug').setLevel(logging.WARNING)
import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='werkzeug')

logger = logging.getLogger(__name__)


def main():
    """Main entry point for web panel"""
    logger.info("=" * 60)
    logger.info("Starting Web Panel")
    logger.info("=" * 60)
    
    try:
        # Initialize core app for database access
        from core.app import app as core_app
        if not core_app.initialize():
            logger.error("Failed to initialize application")
            return 1
        
        # Import and run Flask app
        from web_panel.app import app
        
        logger.info("Web panel starting on http://0.0.0.0:5000")
        logger.info("Make sure the API server is running on http://localhost:8000")
        
        app.run(host='0.0.0.0', port=5000, debug=True)
        
        return 0
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
