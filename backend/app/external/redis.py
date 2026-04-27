import redis.asyncio as redis
from app.external.base import ExternalService
from app.settings import settings
from app.logger import logger
from app.exceptions.exceptions import ExternalServiceException
import json

class RedisService(ExternalService):
    """Service for interacting with Redis.
    
    This service provides a wrapper around Redis for managing code execution results
    and other temporary data. It uses the async Redis client to handle operations
    asynchronously and includes automatic key expiration for cleanup.
    
    The service is primarily used for storing and retrieving code execution logs
    with a configurable TTL (Time To Live) to prevent memory bloat.
    
    Attributes:
        client (redis.Redis): The Redis client instance.
    """
    
    def __init__(self):
        """Initialize the Redis service.
        
        Creates a new Redis client instance with the configured host and port.
        The client is configured to automatically decode responses to strings.
        
        Raises:
            ExternalServiceException: If client initialization fails.
        """
        self.client = None
        try:
            self.client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                decode_responses=True
            )
            logger.info("Redis service initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Redis service: {e}")
            raise ExternalServiceException(str(e), "RedisService")
    
    async def startup(self) -> None:
        """Initialize Redis connection.
        
        This method is called during service startup. Since the Redis client
        is initialized in __init__, this method is currently a no-op.
        """
        pass
    
    async def sanity_check(self) -> None:
        """Verify Redis connection.
        
        This method performs a simple PING test to verify that the service
        is properly initialized and can communicate with Redis.
        
        Raises:
            ExternalServiceException: If the sanity check fails.
        """
        try:
            await self.client.ping()
            logger.info("Redis sanity check passed")
        except Exception as e:
            logger.error(f"Redis sanity check failed: {e}")
            raise ExternalServiceException(str(e), "RedisService")
    
    async def shutdown(self) -> None:
        """Clean up Redis resources.
        
        This method is called during service shutdown. It closes the Redis
        client connection and sets the client to None.
        """
        if self.client:
            await self.client.close()
            self.client = None
        logger.info("Redis service shut down")
    
    ### implementation sanitized for privacy ###

redis_service = RedisService() 