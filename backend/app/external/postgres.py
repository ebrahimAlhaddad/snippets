from sqlalchemy.ext.asyncio import (
    AsyncSession, create_async_engine, async_sessionmaker
)
from typing import Any, Optional, Literal
from sqlalchemy import text, select, desc, asc, func
from sqlalchemy.exc import SQLAlchemyError
from app.external.base import ExternalService
from app.settings import settings
from app.logger import logger
from app.models.db.base import Base
from app.models.db.session import Session # must be imported for Base to be defined
from app.models.db.code_history import CodeHistory # must be imported for Base to be defined
from app.exceptions.exceptions import ExternalServiceException

class PostgresService(ExternalService):
    """Service for interacting with PostgreSQL database.
    
    This service provides a wrapper around SQLAlchemy's async functionality for
    PostgreSQL database operations. It manages database connections, sessions,
    and provides CRUD operations for database models.
    
    The service uses SQLAlchemy's async engine and session management to provide
    efficient database operations. It includes connection pooling, automatic
    table creation, and comprehensive error handling.
    
    Attributes:
        engine (AsyncEngine): The SQLAlchemy async engine instance.
        async_db_session_factory (async_sessionmaker): Factory for creating async database sessions.
    """
    
    def __init__(self):
        """Initialize the Postgres service with empty engine and session factory."""
        self.engine = None
        self.async_db_session_factory = None

    async def startup(self):
        """Initialize PostgreSQL connection and create tables.
        
        This method sets up the async database engine with connection pooling
        and creates the session factory. It also ensures all required tables
        exist in the database by creating them if they don't.
        
        Raises:
            ExternalServiceException: If connection or table creation fails.
        """
        logger.info("Starting up Postgres Service")
        postgres_url = f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
        self.engine = create_async_engine(
            postgres_url,  # e.g. postgresql+asyncpg://user:pass@host/db
            # echo=True,  # Enable SQL echo for debugging
            future=True,
            pool_size=10,
            max_overflow=20,
            pool_timeout=30,
            pool_recycle=1800
        )
        self.async_db_session_factory = async_sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
            class_=AsyncSession
        )

        try:
            async with self.engine.begin() as conn:
                logger.info("Creating tables if they don't exist")
                await conn.run_sync(Base.metadata.create_all)
                # List all tables after creation
                result = await conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"))
                tables = result.scalars().all()
                logger.info(f"Startup Completed: available tables: {tables}")
        except Exception as e:
            msg = f"Failed to connect to Postgres: {str(e)}"
            logger.error(msg)
            raise ExternalServiceException(msg, "PostgresService")

    async def sanity_check(self):
        """Verify PostgreSQL connection.
        
        This method performs a simple test query to verify that the service
        is properly initialized and can communicate with the database.
        
        Raises:
            ExternalServiceException: If the sanity check fails.
        """
        logger.info("Sanity checking Postgres Service")
        try:
            async with self.engine.begin() as conn:
                result = await conn.execute(text("SELECT 1"))
        except SQLAlchemyError as e:
            msg = f"Sanity check failed: {str(e)}"
            logger.error(msg)
            raise ExternalServiceException(msg, "PostgresService")
        logger.info("Sanity check completed")

    async def shutdown(self):
        """Clean up PostgreSQL resources.
        
        This method is called during service shutdown. It disposes of the
        database engine and its connection pool.
        """
        logger.info("Shutting down Postgres Service")
        await self.engine.dispose()
        logger.info("Shutdown completed")

    def _get_db_session(self) -> AsyncSession:
        """Create a new database session.
        
        Returns:
            AsyncSession: A new SQLAlchemy async session instance.
        """
        return self.async_db_session_factory()
    
    @staticmethod
    def get_id(db_obj):
        """Get the primary key information for a database object.
        
        Args:
            db_obj: The database model instance.
            
        Returns:
            str: A string representation of the primary key values.
        """
        # Get primary key values
        id_info = ", ".join(
            f"{key.name}={getattr(db_obj, key.name)}"
            for key in db_obj.__table__.primary_key.columns
        )
        return f"{id_info}"
    
        ### implementation sanitized for privacy ###

    async def delete(self, model, db_obj):
        """Delete a database object.
        
        Args:
            model: The SQLAlchemy model class.
            db_obj: The database object to delete.
            
        Returns:
            bool: True if deletion was successful.
            
        Raises:
            ExternalServiceException: If the delete operation fails.
        """
        async with self._get_db_session() as db_session:
            try:
                await db_session.delete(db_obj)
                await db_session.commit()
                logger.info(f"Successfully deleted {model.__name__} with id {self.get_id(db_obj)} from Database")
                return True
            except SQLAlchemyError as e:
                await db_session.rollback()
                msg = f"Delete failed for {model.__name__} with id {self.get_id(db_obj)}: {str(e)}"
                logger.error(msg)
                raise ExternalServiceException(msg, "PostgresService")

        ### implementation sanitized for privacy ###

    async def delete_list(self, model, filters: dict) -> int:
        """Delete multiple objects based on filters.
        
        This method retrieves all objects matching the given filters and deletes
        them in a single transaction. It uses get_list internally to find the
        objects to delete.
        
        Args:
            model: The SQLAlchemy model class to query.
            filters: Dictionary of column names and values to filter by.
            
        Returns:
            int: Number of records successfully deleted.
            
        Raises:
            ExternalServiceException: If the delete operation fails.
        """
        async with self._get_db_session() as db_session:
            try:
                # Get all items using list_with_pagination
                items = await self.get_list(
                    model=model,
                    filters=filters,
                    skip=0
                )
                
                # Delete each item
                for item in items:
                    await db_session.delete(item)
                
                await db_session.commit()
                
                deleted_count = len(items)
                logger.info(f"Successfully deleted {deleted_count} {model.__name__} records from Database")
                return deleted_count
                
            except SQLAlchemyError as e:
                await db_session.rollback()
                msg = f"Delete list failed for {model.__name__}: {str(e)}"
                logger.error(msg)
                raise ExternalServiceException(msg, "PostgresService")

        ### implementation sanitized for privacy ###

        
postgres_service = PostgresService()