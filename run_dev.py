"""
Development Runner

Used for:
- Debugging
- Headed browser
- Manual testing
"""

import os
import sys
import logging

# Set development environment
os.environ['ENVIRONMENT'] = 'development'
os.environ['LOG_LEVEL'] = 'DEBUG'

# Setup detailed logging for development
logging.basicConfig(
    level=logging.DEBUG,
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
