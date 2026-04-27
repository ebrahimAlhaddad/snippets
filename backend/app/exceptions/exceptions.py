class ExternalServiceException(Exception):
    """Exception raised for errors in external services.
    
    This exception is used when there are issues with external service calls,
    such as API failures, connection errors, or invalid responses from third-party services.
    
    Args:
        message (str): A detailed error message describing what went wrong.
        service_name (str): The name of the external service that encountered the error.
    
    Example:
        >>> raise ExternalServiceException("Failed to connect to API", "ClaudeService")
        External Service Error: ClaudeService: Failed to connect to API
    """
    def __init__(self, message: str, service_name: str):
        self.message = f"External Service Error: {service_name}: {message}"
        super().__init__(self.message)

class ServiceLayerException(Exception):
    """Exception raised for errors in the service layer.
    
    This exception is used for errors that occur within the application's service layer,
    such as business logic errors, data processing failures, or invalid state transitions.
    
    Args:
        message (str): A detailed error message describing what went wrong.
        service_name (str): The name of the service that encountered the error.
    
    Example:
        >>> raise ServiceLayerException("Invalid user state", "UserService")
        Service Layer Error: UserService: Invalid user state
    """
    def __init__(self, message: str, service_name: str):
        self.message = f"Service Layer Error: {service_name}: {message}"
        super().__init__(self.message)

class NotFoundException(Exception):
    """Exception raised when a requested resource is not found.
    
    This exception is used when attempting to access or manipulate a resource
    that doesn't exist in the system, such as a missing user, file, or record.
    
    Args:
        message (str): A detailed error message describing what resource was not found.
    
    Example:
        >>> raise NotFoundException("User with ID 123 not found")
        User with ID 123 not found
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)