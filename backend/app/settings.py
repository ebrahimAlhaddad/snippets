"""Application settings and configuration management.

This module provides centralized configuration management for the backend application
using Pydantic settings. It handles loading and validation of environment variables,
with support for both required and optional settings.

The module implements:
- Environment variable loading with validation
- Default values for optional settings
- Type checking and conversion
- Configuration file (.env) support
- Case-sensitive environment variable handling

Example:
    from app.settings import settings
    
    # Access settings
    log_level = settings.LOG_LEVEL
    max_tokens = settings.MAX_TOKENS
"""

from pydantic import Field
from pydantic_settings import BaseSettings
import logging
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables.
    
    This class defines all configuration parameters for the application,
    including database connections, API keys, and application behavior
    settings. It uses Pydantic for automatic type conversion and validation.
    
    The settings are loaded from environment variables, with support for
    both required and optional parameters. Optional parameters have default
    values, while required parameters must be provided in the environment.
    """

    # Optional settings
    DYNAMO_TABLE_NAME: str = Field(default=None, title="DynamoDB Table Name")
    PROJECT_NAME: str = Field(default="AI Workflow Backend", title="Project Name")
    LOG_LEVEL: str = Field(default=logging.getLevelName(logging.INFO), title="Log Level")
    DISABLE_AUTH: bool = Field(default=False, title="Disable Authentication")
    ### implementation sanitized for privacy ###

    ### implementation sanitized for privacy ###

    class Config:
        """Pydantic model configuration.
        """
        extra = "allow"
        # Look for .env file in the project root (one level up from app)
        env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
        env_file_encoding = "utf-8"
        case_sensitive = True


# Export settings singleton for use throughout the application
settings = Settings() 