"""
State Manager

Tracks current bot state.
Enables crash recovery.
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class StateManager:
    """Manages bot state for recovery and tracking"""
    
    def __init__(self, state_dir: str = 'devices'):
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)
    
    def save_state(self, team_id: int, state: Dict[str, Any]):
        """
        Save current state for a team.
        
        Args:
            team_id: Team ID
            state: State dictionary to save
        """
        state_file = self.state_dir / f"team_{team_id}_state.json"
        
        try:
            state['last_updated'] = datetime.utcnow().isoformat()
            state_file.write_text(json.dumps(state, indent=2))
            logger.debug(f"State saved for team {team_id}")
        except Exception as e:
            logger.error(f"Error saving state for team {team_id}: {e}")
    
    def load_state(self, team_id: int) -> Optional[Dict[str, Any]]:
        """
        Load saved state for a team.
        
        Args:
            team_id: Team ID
            
        Returns:
            State dictionary, or None if not found
        """
        state_file = self.state_dir / f"team_{team_id}_state.json"
        
        if not state_file.exists():
            return None
        
        try:
            state = json.loads(state_file.read_text())
            logger.debug(f"State loaded for team {team_id}")
            return state
        except Exception as e:
            logger.error(f"Error loading state for team {team_id}: {e}")
            return None
    
    def clear_state(self, team_id: int):
        """
        Clear saved state for a team.
        
        Args:
            team_id: Team ID
        """
        state_file = self.state_dir / f"team_{team_id}_state.json"
        
        try:
            if state_file.exists():
                state_file.unlink()
            logger.debug(f"State cleared for team {team_id}")
        except Exception as e:
            logger.error(f"Error clearing state for team {team_id}: {e}")
    
    def update_state(self, team_id: int, updates: Dict[str, Any]):
        """
        Update state with new values (partial update).
        
        Args:
            team_id: Team ID
            updates: Dictionary of updates to merge
        """
        current_state = self.load_state(team_id) or {}
        current_state.update(updates)
        self.save_state(team_id, current_state)
