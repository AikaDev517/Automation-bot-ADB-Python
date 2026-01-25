"""
Main Entry Point - System Bootstrap

Loads config
Connects database
Starts:
- API server
- Bot manager
- Background schedulers

This is the POWER SWITCH of the entire system.
"""

import logging
import sys
from pathlib import Path

# Ensure required directories exist
for dir_name in ['logs', 'devices', 'sessions']:
    dir_path = Path(dir_name)
    dir_path.mkdir(exist_ok=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/system.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Starting Automation Bot System")
    logger.info("=" * 60)
    
    try:
        # Initialize core app
        from core.app import app
        if not app.initialize():
            logger.error("Failed to initialize application")
            return 1
        
        # Initialize managers
        from core.lock_manager import LockManager
        from core.device_manager import DeviceManager
        from core.state_manager import StateManager
        from core.team_manager import TeamManager
        from core.bot_manager import BotManager
        
        lock_manager = LockManager()
        device_manager = DeviceManager(lock_manager)
        state_manager = StateManager()
        team_manager = TeamManager()
        bot_manager = BotManager(
            team_manager=team_manager,
            lock_manager=lock_manager,
            device_manager=device_manager,
            state_manager=state_manager
        )
        
        logger.info("Managers initialized")
        
        # Start API server (if needed)
        # TODO: Start FastAPI server from api/main.py
        
        # Start bot manager for active teams
        logger.info("Loading active teams...")
        active_teams = team_manager.get_active_teams()
        logger.info(f"Found {len(active_teams)} active team(s)")
        
        for team in active_teams:
            team_id = team['id']
            logger.info(f"Starting bot for team {team_id} ({team.get('name', 'Unknown')})")
            if bot_manager.start_bot(team_id):
                logger.info(f"Bot started successfully for team {team_id}")
            else:
                logger.warning(f"Failed to start bot for team {team_id}")
        
        logger.info("System started successfully")
        logger.info("Press Ctrl+C to stop")
        
        # Keep running
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            bot_manager.stop_all_bots()
            logger.info("System stopped")
        
        return 0
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    sys.exit(main())
