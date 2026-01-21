from database.session import get_db
from database.models import Session, Credential, LoginAttempt
from typing import Optional, Dict
import json
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages sessions in the database"""
    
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
        user_id: Optional[int] = None,
        device_id: Optional[str] = None,
        expires_in_hours: int = 24
    ) -> bool:
        """
        Save session to database
        Returns True if successful, False otherwise
        """
        try:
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
                    existing_session.user_id = user_id
                    existing_session.device_id = device_id
                    existing_session.is_active = True
                    existing_session.updated_at = datetime.utcnow()
                    existing_session.expires_at = expires_at
                else:
                    # Create new session
                    new_session = Session(
                        session_id=session_id,
                        user_id=user_id,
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
    def get_credentials(user_id: int, platform: str = 'managment.io') -> Optional[Dict]:
        """
        Get credentials for a user
        Returns dict with username and password, or None if not found
        """
        try:
            with get_db() as db:
                credential = db.query(Credential).filter(
                    Credential.user_id == user_id,
                    Credential.platform == platform,
                    Credential.is_active == True
                ).first()
                
                if not credential:
                    logger.warning(f"Credentials not found for user {user_id}")
                    return None
                
                return {
                    'username': credential.username,
                    'password': credential.password
                }
                
        except Exception as e:
            logger.error(f"Error getting credentials: {e}")
            return None
    
    @staticmethod
    def log_login_attempt(
        user_id: int,
        status: str,
        session_id: Optional[str] = None,
        otp_required: bool = False,
        error_message: Optional[str] = None
    ) -> bool:
        """
        Log a login attempt
        Returns True if successful, False otherwise
        """
        try:
            with get_db() as db:
                attempt = LoginAttempt(
                    user_id=user_id,
                    session_id=session_id,
                    status=status,
                    otp_required=otp_required,
                    error_message=error_message
                )
                db.add(attempt)
                db.commit()
                logger.info(f"Login attempt logged for user {user_id}: {status}")
                return True
                
        except Exception as e:
            logger.error(f"Error logging login attempt: {e}")
            return False
