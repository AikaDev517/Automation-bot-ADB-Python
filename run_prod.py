"""
Production Runner

Used for:
- Windows VPS
- NSSM service
- Headless automation
- Auto-restart
"""

import os
import sys
import logging

# Set production environment
os.environ['ENVIRONMENT'] = 'production'
os.environ['LOG_LEVEL'] = 'INFO'

# Setup production logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

if __name__ == '__main__':
    # Import and run main
    from main import main
    sys.exit(main())
