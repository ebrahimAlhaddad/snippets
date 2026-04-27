"""Logging configuration and utilities for the backend application.

This module provides centralized logging configuration for the application,
including request ID tracking, custom error formatting, and consistent log
formatting across all components. It exports a singleton logger instance
that should be used throughout the application.

The module implements:
- Request ID correlation using asgi_correlation_id
- Detailed error formatting with stack trace information
- Consistent log format across all handlers
- Configurable log levels through application settings

Example:
    from app.logger import logger
    
    logger.info("Application started")
    logger.error("An error occurred", exc_info=True)
"""

import logging, sys
from asgi_correlation_id import CorrelationIdFilter
from app.settings import settings


def get_request_id_handler() -> logging.Handler:    
    """Create and configure a logging handler with request ID correlation.
    
    This function creates a StreamHandler that adds correlation IDs to log
    messages, enabling request tracing across distributed systems. The correlation
    ID is a 32-character UUID that helps track related log entries across
    different components of the application. Each ID is unique to the request.
    
    Returns:
        logging.Handler: A configured StreamHandler with correlation ID filtering.
        
    Example:
        handler = get_request_id_handler()
        logger.addHandler(handler)
    """
    cid_filter = CorrelationIdFilter(uuid_length=32)
    console_handler = logging.StreamHandler()
    console_handler.addFilter(cid_filter)
    return console_handler


class DetailedErrorFormatter(logging.Formatter):
    """Custom formatter that enhances error messages with detailed context.
    
    This formatter extends the standard logging.Formatter to provide more
    detailed information for error-level messages. It includes:
    - Exception type and message
    - File name and line number where the error occurred
    - Special handling for ExceptionGroup instances
    
    The formatter automatically detects error-level messages and enhances
    them with additional context from the exception information.
    
    Example:
        formatter = DetailedErrorFormatter()
        handler.setFormatter(formatter)
    """
    
    def format(self, record):
        """Format the log record with enhanced error information.
        
        For error-level messages, this method adds detailed exception information
        including the exception type, message, and location. It handles both
        regular exceptions and ExceptionGroup instances.
        
        Args:
            record: The log record to format.
            
        Returns:
            str: The formatted log message with enhanced error context.
        """
        if record.levelno >= logging.ERROR:
            # For errors, include the actual error and its location
            if hasattr(record, 'exc_info') and record.exc_info:
                exc_type, exc_value, exc_traceback = record.exc_info
                if exc_traceback:
                    # Handle ExceptionGroup
                    if isinstance(exc_value, ExceptionGroup):
                        # Get the first exception from the group
                        first_exc = exc_value.exceptions[0]
                        if hasattr(first_exc, '__traceback__'):
                            tb = first_exc.__traceback__
                            while tb.tb_next:
                                tb = tb.tb_next
                            frame = tb.tb_frame
                            record.exc_text = f"{type(first_exc).__name__}: {str(first_exc)} at {frame.f_code.co_filename}:{frame.f_lineno}"
                    else:
                        # Handle regular exceptions
                        tb = exc_traceback
                        while tb.tb_next:
                            tb = tb.tb_next
                        frame = tb.tb_frame
                        record.exc_text = f"{exc_type.__name__}: {exc_value} at {frame.f_code.co_filename}:{frame.f_lineno}"
        return super().format(record)


# Configure basic logging with request ID correlation
logging.basicConfig(
    handlers=[get_request_id_handler()],
    level=settings.LOG_LEVEL,
    format='%(asctime)s: %(name)s[%(correlation_id)s] [%(levelname)s] %(filename)s:%(funcName)s - %(message)s'
)

# Set the custom formatter for the root logger
for handler in logging.getLogger().handlers:
    handler.setFormatter(DetailedErrorFormatter(handler.formatter._fmt))

# Export singleton logger instance for use throughout the application
logger = logging.getLogger("showcase-backend")
