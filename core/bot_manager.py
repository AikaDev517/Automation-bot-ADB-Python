"""
Bot Manager

Starts / stops bots per team.
Reads active teams from DB.
Ensures no duplicate runs.
"""

import logging
import threading
from typing import Dict, Optional, List
from core.team_manager import TeamManager
from core.lock_manager import LockManager
from core.device_manager import DeviceManager
from core.state_manager import StateManager

logger = logging.getLogger(__name__)


class BotManager:
    """Manages bot lifecycle for teams"""
    
    def __init__(
        self,
        team_manager: TeamManager,
        lock_manager: LockManager,
        device_manager: DeviceManager,
        state_manager: StateManager
    ):
        self.team_manager = team_manager
        self.lock_manager = lock_manager
        self.device_manager = device_manager
        self.state_manager = state_manager
        
        self.running_bots: Dict[int, threading.Thread] = {}
        self.bot_stop_flags: Dict[int, bool] = {}
    
    def start_bot(self, team_id: int) -> bool:
        """
        Start a bot for a team.
        
        Args:
            team_id: Team ID to start bot for
            
        Returns:
            True if started, False if already running or error
        """
        # Check if already running
        if team_id in self.running_bots:
            logger.warning(f"Bot for team {team_id} is already running")
            return False
        
        # Acquire team lock
        if not self.lock_manager.acquire_team_lock(team_id):
            logger.warning(f"Could not acquire lock for team {team_id}")
            return False
        
        # Get team data
        team = self.team_manager.get_team(team_id)
        if not team:
            logger.error(f"Team {team_id} not found")
            self.lock_manager.release_team_lock(team_id)
            return False
        
        # Start bot thread
        self.bot_stop_flags[team_id] = False
        bot_thread = threading.Thread(
            target=self._run_bot,
            args=(team_id, team),
            daemon=True
        )
        bot_thread.start()
        self.running_bots[team_id] = bot_thread
        
        logger.info(f"Bot started for team {team_id}")
        return True
    
    def stop_bot(self, team_id: int) -> bool:
        """
        Stop a bot for a team.
        
        Args:
            team_id: Team ID to stop bot for
            
        Returns:
            True if stopped, False if not running
        """
        if team_id not in self.running_bots:
            logger.warning(f"Bot for team {team_id} is not running")
            return False
        
        # Set stop flag
        self.bot_stop_flags[team_id] = True
        
        # Wait for thread to finish (with timeout)
        thread = self.running_bots[team_id]
        thread.join(timeout=30)
        
        # Cleanup
        if team_id in self.running_bots:
            del self.running_bots[team_id]
        if team_id in self.bot_stop_flags:
            del self.bot_stop_flags[team_id]
        
        # Release locks
        self.lock_manager.release_team_lock(team_id)
        
        logger.info(f"Bot stopped for team {team_id}")
        return True
    
    def _run_bot(self, team_id: int, team: Dict):
        """
        Main bot execution loop.
        
        This is where the actual automation happens.
        
        Args:
            team_id: Team ID
            team: Team data dictionary
        """
        login_workflow = None
        device_id = None
        
        try:
            logger.info(f"Bot running for team {team_id} ({team.get('name', 'Unknown')})")
            
            # Save initial state
            self.state_manager.save_state(team_id, {
                'status': 'initializing',
                'team_id': team_id
            })
            
            # Step 1: Assign device
            logger.info(f"Step 1: Assigning device for team {team_id}")
            device_id = self.device_manager.assign_device_to_team(team_id)
            if not device_id:
                logger.warning(f"No device available for team {team_id}, continuing without device")
            else:
                logger.info(f"Device {device_id} assigned to team {team_id}")
            
            # Step 2: Login to managment.io
            logger.info(f"Step 2: Logging in to managment.io for team {team_id}")
            from automation.managment.login_workflow import LoginWorkflow
            import os
            
            # Check if we're in development mode (headless=False for visible browser)
            is_dev = os.environ.get('ENVIRONMENT', '').lower() == 'development'
            
            # TODO: Get phone number from ReddyCredential for this team
            phone_number = None  # TODO: Fetch from ReddyCredential.phone_number
            
            login_workflow = LoginWorkflow(
                team_id=team_id,
                headless=not is_dev,  # Visible browser in dev mode
                otp_service=None,  # TODO: Configure OTP service if needed
                phone_number=phone_number,
                dashboard_url='https://managment.io/en/admin/',
                login_url='https://managment.io/signin/'
            )
            
            login_result = login_workflow.execute()
            
            if login_result['status'] != 'success':
                logger.error(f"Login failed for team {team_id}: {login_result.get('error', 'Unknown error')}")
                self.state_manager.save_state(team_id, {
                    'status': 'login_failed',
                    'error': login_result.get('error', 'Login failed'),
                    'team_id': team_id
                })
                return
            
            logger.info(f"Login successful for team {team_id}")
            self.state_manager.save_state(team_id, {
                'status': 'logged_in',
                'session_id': login_result.get('session_id'),
                'team_id': team_id
            })
            
            # Step 3: Main bot loop - process transactions
            logger.info(f"Step 3: Starting main bot loop for team {team_id}")
            self.state_manager.save_state(team_id, {
                'status': 'running',
                'team_id': team_id
            })
            
            while not self.bot_stop_flags.get(team_id, False):
                # TODO: Implement transaction processing logic here
                # - Check for pending transactions
                # - Process deposits/withdrawals
                # - Handle wallet operations
                
                # For now, just keep the bot alive
                import time
                time.sleep(30)  # Check every 30 seconds
                
                if self.bot_stop_flags.get(team_id, False):
                    break
            
            # Save final state
            self.state_manager.save_state(team_id, {
                'status': 'stopped',
                'team_id': team_id
            })
            logger.info(f"Bot stopped for team {team_id}")
            
        except Exception as e:
            logger.error(f"Error in bot for team {team_id}: {e}", exc_info=True)
            self.state_manager.save_state(team_id, {
                'status': 'error',
                'error': str(e),
                'team_id': team_id
            })
        finally:
            # Cleanup
            if login_workflow:
                try:
                    # LoginWorkflow cleanup is handled in its execute() method
                    pass
                except:
                    pass
            
            if device_id:
                try:
                    self.device_manager.release_device(device_id)
                except:
                    pass
            
            self.lock_manager.release_team_lock(team_id)
    
    def is_bot_running(self, team_id: int) -> bool:
        """Check if bot is running for a team"""
        return team_id in self.running_bots
    
    def get_running_teams(self) -> List[int]:
        """Get list of team IDs with running bots"""
        return list(self.running_bots.keys())
    
    def stop_all_bots(self):
        """Stop all running bots"""
        team_ids = list(self.running_bots.keys())
        for team_id in team_ids:
            self.stop_bot(team_id)
