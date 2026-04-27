from abc import ABC, abstractmethod
from functools import wraps
from app.logger import logger

class ExternalService(ABC):
    """Base abstract class for all external services.
    
    This class defines the interface that all external service implementations must follow.
    It provides a standardized way to manage the lifecycle of external service connections,
    including initialization, health checks, and cleanup.
    
    All external services (e.g., database connections, API clients, message queues) should
    inherit from this class and implement its abstract methods.
    
    Example:
        >>> class MyExternalService(ExternalService):
        ...     async def startup(self):
        ...         # Initialize connection
        ...         pass
        ...     async def sanity_check(self):
        ...         # Verify service health
        ...         pass
        ...     async def shutdown(self):
        ...         # Cleanup resources
        ...         pass
    """

    @abstractmethod
    async def startup(self) -> None:
        """Initialize the service connection.
        
        This method should be called when the application starts up to establish
        connections to external services. It should handle all necessary setup,
        including:
        - Connection initialization
        - Authentication setup
        - Resource allocation
        - Configuration validation
        
        Raises:
            ExternalServiceException: If the service fails to initialize properly.
        """
        pass
    
    @abstractmethod
    async def sanity_check(self) -> None:
        """Verify the service is working correctly.
        
        This method performs a health check on the external service to ensure it's
        functioning as expected. It should:
        - Test basic connectivity
        - Verify authentication
        - Check service availability
        - Validate configuration
        
        Raises:
            ExternalServiceException: If the service fails the health check.
        """
        pass
    
    @abstractmethod
    async def shutdown(self) -> None:
        """Clean up resources.
        
        This method should be called when the application is shutting down to properly
        clean up resources used by the external service. It should:
        - Close connections
        - Release resources
        - Cancel pending operations
        - Log cleanup status
        
        Note:
            This method should be idempotent, meaning it can be called multiple times
            without causing issues.
        """
        pass 