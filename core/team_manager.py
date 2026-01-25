"""
Team Manager

Loads teams from DB.
Handles team lifecycle.
Reacts to add/remove actions.
"""

import logging
from typing import List, Optional, Dict
from database.session import get_db
from database.models import Team

logger = logging.getLogger(__name__)


class TeamManager:
    """Manages teams from database"""
    
    def __init__(self):
        pass
    
    def get_active_teams(self) -> List[Dict]:
        """
        Get all active teams from database.
        
        Returns:
            List of team dictionaries
        """
        try:
            with get_db() as db:
                teams = db.query(Team).filter(Team.is_active == True).all()
                return [self._team_to_dict(team) for team in teams]
        except Exception as e:
            logger.error(f"Error getting active teams: {e}")
            return []
    
    def get_team(self, team_id: int) -> Optional[Dict]:
        """
        Get a specific team by ID.
        
        Args:
            team_id: Team ID
            
        Returns:
            Team dictionary, or None if not found
        """
        try:
            with get_db() as db:
                team = db.query(Team).filter(Team.id == team_id).first()
                return self._team_to_dict(team) if team else None
        except Exception as e:
            logger.error(f"Error getting team {team_id}: {e}")
            return None
    
    def _team_to_dict(self, team) -> Dict:
        """Convert team model to dictionary"""
        if not team:
            return {}
        
        return {
            'id': team.id,
            'name': team.name,
            'description': team.description,
            'is_active': team.is_active,
            'created_at': team.created_at.isoformat() if team.created_at else None,
            'updated_at': team.updated_at.isoformat() if team.updated_at else None
        }
