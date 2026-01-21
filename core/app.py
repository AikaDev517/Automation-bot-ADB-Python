"""
Core application initialization

Initializes:
- Config
- Database
- Services
"""

import logging
import yaml
import os
from pathlib import Path
from database.session import init_database, engine
from database.models import Base

logger = logging.getLogger(__name__)


class App:
    """Main application class that initializes the system"""
    
    def __init__(self, config_dir: str = 'config'):
        self.config_dir = Path(config_dir)
        self.config = {}
        self.initialized = False
    
    def load_config(self):
        """Load all configuration files"""
        try:
            # Load app.yaml
            app_config_path = self.config_dir / 'app.yaml'
            if app_config_path.exists():
                with open(app_config_path, 'r') as f:
                    self.config['app'] = yaml.safe_load(f) or {}
            else:
                self.config['app'] = {}
                logger.warning(f"app.yaml not found at {app_config_path}")
            
            # Load browser.yaml
            browser_config_path = self.config_dir / 'browser.yaml'
            if browser_config_path.exists():
                with open(browser_config_path, 'r') as f:
                    self.config['browser'] = yaml.safe_load(f) or {}
            else:
                self.config['browser'] = {}
                logger.warning(f"browser.yaml not found at {browser_config_path}")
            
            # Load adb.yaml
            adb_config_path = self.config_dir / 'adb.yaml'
            if adb_config_path.exists():
                with open(adb_config_path, 'r') as f:
                    self.config['adb'] = yaml.safe_load(f) or {}
            else:
                self.config['adb'] = {}
                logger.warning(f"adb.yaml not found at {adb_config_path}")
            
            # Load defaults.yaml
            defaults_config_path = self.config_dir / 'defaults.yaml'
            if defaults_config_path.exists():
                with open(defaults_config_path, 'r') as f:
                    self.config['defaults'] = yaml.safe_load(f) or {}
            else:
                self.config['defaults'] = {}
                logger.warning(f"defaults.yaml not found at {defaults_config_path}")
            
            logger.info("Configuration loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return False
    
    def init_database(self):
        """Initialize database connection and create tables"""
        try:
            init_database()
            logger.info("Database initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            return False
    
    def initialize(self):
        """Initialize the entire application"""
        if self.initialized:
            logger.warning("App already initialized")
            return True
        
        logger.info("Initializing application...")
        
        # Load configuration
        if not self.load_config():
            logger.error("Failed to load configuration")
            return False
        
        # Initialize database
        if not self.init_database():
            logger.error("Failed to initialize database")
            return False
        
        self.initialized = True
        logger.info("Application initialized successfully")
        return True
    
    def get_config(self, section: str = None):
        """Get configuration"""
        if section:
            return self.config.get(section, {})
        return self.config


# Global app instance
app = App()
