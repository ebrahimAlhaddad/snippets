from fastapi import HTTPException, status, Request
import boto3, uuid
from app.external.base import ExternalService
from app.settings import settings
from app.logger import logger
from app.exceptions.exceptions import ExternalServiceException
from app.models.user import CognitoUser

class CognitoService(ExternalService):
    """Service for interacting with AWS Cognito user authentication.
    
    This service provides a wrapper around AWS Cognito for user authentication and
    management. It handles user verification, token validation, and user attribute
    retrieval. The service can be disabled via environment variables for development
    or testing purposes.
    
    The service uses the AWS Cognito Identity Provider (Cognito-IdP) client to
    interact with the Cognito service. When authentication is disabled, it returns
    a dummy user for development purposes.
    
    Attributes:
        client (boto3.client): The AWS Cognito-IdP client instance.
    """
    
    def __init__(self):
        """Initialize the Cognito service with an empty client."""
        self.client = None

    async def startup(self):
        """Initialize the Cognito client.
        
        This method initializes the AWS Cognito-IdP client if authentication is
        enabled. If authentication is disabled via environment variables, the client
        remains None and a dummy user will be used instead.
        
        Raises:
            ExternalServiceException: If client initialization fails.
        """
        logger.info("Starting up Cognito Service")
        try:
            if settings.DISABLE_AUTH:
                logger.info("Cognito Service disabled via environment variable")
                self.client = None
            else:
                self.client = boto3.client('cognito-idp')
            logger.info("Cognito Service started successfully")
        except Exception as e:
            msg = f"Failed to initialize Cognito client: {str(e)}"
            logger.error(msg)
            raise ExternalServiceException(msg, "CognitoService")

    async def sanity_check(self):
        """Verify the Cognito service is working correctly.
        
        This method performs a simple test by attempting to list user pools to
        verify that the service is properly initialized and can communicate with
        AWS Cognito. If authentication is disabled, this check is skipped.
        
        Raises:
            ExternalServiceException: If the sanity check fails.
        """
        logger.info("Sanity checking Cognito Service")
        if settings.DISABLE_AUTH:
            logger.info("Cognito Service disabled via environment variable")
            return
        try:
            response = self.client.list_user_pools(MaxResults=1)
            logger.info("Cognito Service sanity check completed")
        except Exception as e:
            msg = f"Cognito Service sanity check failed: {str(e)}"
            logger.error(msg)
            raise ExternalServiceException(msg, "CognitoService")

    async def get_user(self, request: Request):
        """Retrieve user attributes using the provided access token.
        
        This method extracts the access token from the request headers and uses it
        to fetch the user's attributes from Cognito. If authentication is disabled,
        it returns a dummy user instead.
        
        Args:
            request (Request): The FastAPI request object containing the authorization header.
        
        Returns:
            CognitoUser: A user object containing the user's attributes.
        
        Raises:
            HTTPException: If the authorization header is missing or invalid (401).
            ExternalServiceException: If there's an error fetching user data.
        """
        headers = request.headers
        if settings.DISABLE_AUTH:
            logger.info("Cognito Service disabled via environment variable")
            return CognitoUser(Username=f"dummy_user")
        logger.info("Fetching user data from Cognito")
        auth_header = headers.get("Authorization") or headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid Authorization header")
        try:
            access_token = auth_header[len("Bearer "):].strip()
            response = self.client.get_user(AccessToken=access_token)
            return CognitoUser(**response)
        except self.client.exceptions.NotAuthorizedException:
            msg = "The access token is invalid or expired."
            logger.error(msg)
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=msg)
        except Exception as e:
            msg = f"Failed to fetch user data: {str(e)}"
            logger.error(msg)
            raise ExternalServiceException(msg, "CognitoService")

    async def shutdown(self):
        """Clean up resources.
        
        This method is called during service shutdown. Since the AWS Cognito client
        doesn't require explicit cleanup, this method primarily logs the shutdown event.
        """
        logger.info("Shutting down Cognito Service")
        # No cleanup needed for the Cognito client
        logger.info("Cognito Service shutdown completed")

# Provide service as singleton
cognito_service = CognitoService()
