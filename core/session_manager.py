from database.session import get_db
from database.models import Session, ManagementCredential, ReddyCredential, LoginAttempt
from typing import Optional, Dict
import json
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages sessions in the database"""
    
    @staticmethod
    def get_existing_session_id(team_id: int, user_id: Optional[int] = None) -> Optional[str]:
        """
        Get existing active session ID for a team
        Returns session_id if found, None otherwise
        
        Args:
            team_id: Team ID (preferred)
            user_id: User ID (for backward compatibility, treated as team_id)
        """
        try:
            # Backward compatibility: use user_id as team_id if team_id not provided
            if team_id is None and user_id is not None:
                team_id = user_id
                
            with get_db() as db:
                session = db.query(Session).filter(
                    Session.team_id == team_id,
                    Session.is_active == True
                ).order_by(Session.updated_at.desc()).first()
                
                if not session:
                    logger.info(f"No existing session found for team {team_id}")
                    return None
                
                # Check if session expired
                if session.expires_at and session.expires_at < datetime.utcnow():
                    logger.info(f"Existing session {session.session_id} for team {team_id} expired")
                    return None
                
                logger.info(f"Found existing session {session.session_id} for team {team_id}")
                return session.session_id
                
        except Exception as e:
            logger.error(f"Error getting existing session for team {team_id}: {e}")
            return None
    
    @staticmethod
    def load_session(session_id: str) -> Optional[Dict]:
        """
        Load session from database
        Returns dict with cookies and session_storage, or None if not found
        """
        try:
            with get_db() as db:
                session = db.query(Session).filter(
                    Session.session_id == session_id,
                    Session.is_active == True
                ).first()
                
                if not session:
                    logger.info(f"Session {session_id} not found")
                    return None
                
                # Check if session expired
                if session.expires_at and session.expires_at < datetime.utcnow():
                    logger.info(f"Session {session_id} expired")
                    return None
                
                result = {
                    'cookies': json.loads(session.cookies) if session.cookies else [],
                    'session_storage': json.loads(session.session_data) if session.session_data else {}
                }
                
                logger.info(f"Session {session_id} loaded successfully")
                return result
                
        except Exception as e:
            logger.error(f"Error loading session: {e}")
            return None
    
    @staticmethod
    def save_session(
        session_id: str,
        session_data: Dict,
        team_id: Optional[int] = None,
        user_id: Optional[int] = None,  # Backward compatibility - treated as team_id
        device_id: Optional[str] = None,
        expires_in_hours: int = 24
    ) -> bool:
        """
        Save session to database
        Returns True if successful, False otherwise
        
        Args:
            team_id: Team ID (preferred)
            user_id: User ID (for backward compatibility, treated as team_id)
        """
        try:
            # Backward compatibility: use user_id as team_id if team_id not provided
            if team_id is None and user_id is not None:
                team_id = user_id
                
            with get_db() as db:
                # Check if session exists
                existing_session = db.query(Session).filter(
                    Session.session_id == session_id
                ).first()
                
                cookies = json.dumps(session_data.get('cookies', []))
                session_storage = json.dumps(session_data.get('session_storage', {}))
                expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours)
                
                if existing_session:
                    # Update existing session
                    existing_session.session_data = session_storage
                    existing_session.cookies = cookies
                    existing_session.team_id = team_id
                    existing_session.device_id = device_id
                    existing_session.is_active = True
                    existing_session.updated_at = datetime.utcnow()
                    existing_session.expires_at = expires_at
                else:
                    # Create new session
                    new_session = Session(
                        session_id=session_id,
                        team_id=team_id,
                        device_id=device_id,
                        session_data=session_storage,
                        cookies=cookies,
                        is_active=True,
                        expires_at=expires_at
                    )
                    db.add(new_session)
                
                db.commit()
                logger.info(f"Session {session_id} saved successfully")
                return True
                
        except Exception as e:
            logger.error(f"Error saving session: {e}")
            return False
    
    @staticmethod
    def get_credentials(team_id: int, platform: str = 'managment.io', user_id: Optional[int] = None) -> Optional[Dict]:
        """
        Get credentials for a team
        Returns dict with username and password, or None if not found
        
        Args:
            team_id: Team ID (preferred)
            platform: Platform name ('managment.io' or 'reddy')
            user_id: User ID (for backward compatibility, treated as team_id)
        """
        try:
            # Backward compatibility: use user_id as team_id if team_id not provided
            if team_id is None and user_id is not None:
                team_id = user_id
                
            with get_db() as db:
                if platform.lower() == 'managment.io' or platform.lower() == 'management.io':
                    credential = db.query(ManagementCredential).filter(
                        ManagementCredential.team_id == team_id,
                        ManagementCredential.is_active == True
                    ).first()
                    
                    if not credential:
                        logger.warning(f"Management credentials not found for team {team_id}")
                        return None
                    
                    return {
                        'username': credential.username,
                        'password': credential.password
                    }
                elif platform.lower() == 'reddy':
                    credential = db.query(ReddyCredential).filter(
                        ReddyCredential.team_id == team_id,
                        ReddyCredential.is_active == True
                    ).first()
                    
                    if not credential:
                        logger.warning(f"Reddy credentials not found for team {team_id}")
                        return None
                    
                    return {
                        'api_key': credential.api_key,
                        'api_secret': credential.api_secret,
                        'phone_number': credential.phone_number
                    }
                else:
                    logger.warning(f"Unknown platform: {platform}")
                    return None
                
        except Exception as e:
            logger.error(f"Error getting credentials: {e}")
            return None
    
    @staticmethod
    def log_login_attempt(
        team_id: int,
        status: str,
        session_id: Optional[str] = None,
        otp_required: bool = False,
        error_message: Optional[str] = None,
        user_id: Optional[int] = None  # Backward compatibility - treated as team_id
    ) -> bool:
        """
        Log a login attempt
        Returns True if successful, False otherwise
        
        Args:
            team_id: Team ID (preferred)
            user_id: User ID (for backward compatibility, treated as team_id)
        """
        try:
            # Backward compatibility: use user_id as team_id if team_id not provided
            if team_id is None and user_id is not None:
                team_id = user_id
                
            with get_db() as db:
                attempt = LoginAttempt(
                    team_id=team_id,
                    session_id=session_id,
                    status=status,
                    otp_required=otp_required,
                    error_message=error_message
                )
                db.add(attempt)
                db.commit()
                logger.info(f"Login attempt logged for team {team_id}: {status}")
                return True
                
        except Exception as e:
            logger.error(f"Error logging login attempt: {e}")
            return False
