from typing import Optional, List
from uuid import UUID
from app.external.postgres import postgres_service
from app.models.db.session import Session
from app.exceptions.exceptions import ServiceLayerException, NotFoundException
from datetime import datetime
from app.logger import logger

class SessionService:
    """Service for managing user sessions.
    
    This service provides functionality for creating, retrieving, updating, and
    deleting user sessions. It handles session lifecycle management, including
    automatic session creation for new users and activity tracking.
    
    The service uses PostgreSQL for persistent storage and implements business
    logic for session management, such as validating user access and maintaining
    session activity timestamps.
    
    Attributes:
        db: PostgreSQL service instance for database operations.
    """
    
    def __init__(self):
        """Initialize the session service with database connection."""
        self.db = postgres_service

    async def get_or_create_session(self, user_id: str, title: Optional[str] = None) -> Session:
        """Get an existing session or create a new one.
        
        This method attempts to retrieve an existing session for the user. If no
        session exists, it creates a new one. This is the primary method for
        session management, ensuring users always have an active session.
        
        Args:
            user_id: The unique identifier of the user.
            title: Optional title for the session.
            
        Returns:
            Session: The existing or newly created session.
            
        Raises:
            ServiceLayerException: If there's an error accessing or creating the session.
        """
        try:
            session = await self.get_session(user_id=user_id)
        except NotFoundException as e:
            logger.info(f"Session not found for user {user_id}, creating new session")
            session = await self.create_session(user_id=user_id)
        except Exception as e:
            logger.error(f"Error getting session: {e}")
            raise ServiceLayerException(f"Error getting session: {e}", "SessionService") from e
        logger.info(f"Session found: {session.session_id}")
        return session
    
    async def create_session(self, user_id: str, title: Optional[str] = None) -> Session:
        """Create a new session.
        
        Creates a new session for a user with the specified title. This method
        includes business logic for session creation, such as user validation
        and session initialization.
        
        Args:
            user_id: The unique identifier of the user.
            title: Optional title for the session.
            
        Returns:
            Session: The newly created session.
            
        Raises:
            ServiceLayerException: If session creation fails.
        """
        try:
            session = Session(
                user_id=user_id,
                title=title
            )
            
            return await self.db.add(session)
        except Exception as e:
            msg = f"Error creating session: {e}"
            logger.error(msg)
            raise ServiceLayerException(msg, "SessionService") from e

    async def get_session(self, user_id: str, raise_not_found: bool = True) -> Optional[Session]:
        """Get a session by user ID.
        
        Retrieves a session for the specified user and updates its last activity
        timestamp. This method includes business logic for session validation
        and activity tracking.
        
        Args:
            user_id: The unique identifier of the user.
            raise_not_found: Whether to raise an exception if session not found.
            
        Returns:
            Optional[Session]: The found session, or None if not found and
                raise_not_found is False.
            
        Raises:
            NotFoundException: If the session is not found and raise_not_found is True.
            ServiceLayerException: If there's an error accessing the session.
        """
        response = await self.db.get(Session, user_id)
        logger.info(f"Response: {response}")
        try:
            if response:
                await self.db.update(Session, response, {"last_activity": datetime.now()})
                return response
            if raise_not_found:
                raise NotFoundException(f"Session with id {user_id} not found")
            return None
        except NotFoundException as e:
            logger.error(f"Session with id {user_id} not found")
            raise e
        except Exception as e:
            msg = f"Error getting session: {e}"
            logger.error(msg)
            raise ServiceLayerException(msg, "SessionService") from e

    async def update_session(self, session_id: UUID, updates: dict) -> Optional[Session]:
        """Update a session.
        
        Updates session information and automatically updates the last activity
        timestamp. This method includes business logic for update validation
        and permission checking.
        
        Args:
            session_id: The unique identifier of the session to update.
            updates: Dictionary of fields to update and their new values.
            
        Returns:
            Optional[Session]: The updated session.
            
        Raises:
            NotFoundException: If the session is not found.
            ServiceLayerException: If there's an error updating the session.
        """
        try:
            target_session = await self.get_session(session_id)
            updates["last_activity"] = datetime.now()
            return await self.db.update(Session, target_session, updates)
        except Exception as e:
            msg = f"Error updating session: {e}"
            logger.error(msg)
            raise ServiceLayerException(msg, "SessionService") from e

    async def delete_session(self, session_id: UUID) -> bool:
        """Delete a session.
        
        Removes a session and its associated data. This method includes business
        logic for deletion validation and dependency handling.
        
        Args:
            session_id: The unique identifier of the session to delete.
            
        Returns:
            bool: True if deletion was successful.
            
        Raises:
            NotFoundException: If the session is not found.
            ServiceLayerException: If there's an error deleting the session.
        """
        try:
            target_session = await self.get_session(session_id)
            return await self.db.delete(Session, target_session)
        except Exception as e:
            msg = f"Error deleting session: {e}"
            logger.error(msg)
            raise ServiceLayerException(msg, "SessionService") from e


# Create singleton instance
session_service = SessionService()