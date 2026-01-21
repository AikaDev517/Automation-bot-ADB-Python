"""
Bot Manager

Starts / stops bots per team.
Reads active teams from DB.
Ensures no duplicate runs.
"""

import logging
import threading
from typing import Dict, Optional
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
        TODO: Implement the actual bot logic here.
        
        Args:
            team_id: Team ID
            team: Team data dictionary
        """
        try:
            logger.info(f"Bot running for team {team_id}")
            
            # Save initial state
            self.state_manager.save_state(team_id, {
                'status': 'running',
                'team_id': team_id
            })
            
            # TODO: Implement actual bot workflow:
            # 1. Assign device
            # 2. Login to managment.io
            # 3. Process transactions
            # 4. Handle wallet operations
            
            # Placeholder loop
            while not self.bot_stop_flags.get(team_id, False):
                # Check for transactions to process
                # Process transactions
                # Sleep and check again
                import time
                time.sleep(10)
                
                if self.bot_stop_flags.get(team_id, False):
                    break
            
            # Save final state
            self.state_manager.save_state(team_id, {
                'status': 'stopped',
                'team_id': team_id
            })
            
        except Exception as e:
            logger.error(f"Error in bot for team {team_id}: {e}")
            self.state_manager.save_state(team_id, {
                'status': 'error',
                'error': str(e),
                'team_id': team_id
            })
        finally:
            # Cleanup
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
