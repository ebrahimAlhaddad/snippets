import boto3
from botocore.exceptions import ClientError
from app.external.base import ExternalService
from app.settings import settings
from app.logger import logger
from app.exceptions.exceptions import ExternalServiceException
from langchain_community.chat_message_histories.dynamodb import DynamoDBChatMessageHistory


class DynamoService(ExternalService):
    """Service for interacting with AWS DynamoDB.
    
    This service provides a wrapper around AWS DynamoDB for storing and retrieving
    chat history and other application data. It uses the DynamoDB resource client
    to interact with the database and provides methods for managing chat history
    through the LangChain DynamoDB chat message history implementation.
    
    The service can be disabled via environment variables for development or testing
    purposes. When disabled, chat history operations will be skipped.
    
    Attributes:
        client (boto3.resource): The AWS DynamoDB resource client instance.
        table (boto3.resource.Table): The DynamoDB table instance.
        table_name (str): The name of the DynamoDB table to use.
    """
    
    def __init__(self):
        """Initialize the DynamoDB service with empty client and table instances."""
        self.client = None
        self.table = None
        self.table_name = settings.DYNAMO_TABLE_NAME
    
    async def startup(self) -> None:
        """Initialize DynamoDB connection.
        
        This method initializes the AWS DynamoDB resource client and connects to
        the specified table. It sets up the necessary resources for database
        operations.
        
        Raises:
            ExternalServiceException: If client initialization fails.
        """
        try:
            self.client = boto3.resource('dynamodb')
            self.table = self.client.Table(self.table_name)
            logger.info(f"DynamoDB service initialized with table: {self.table_name}")
        except Exception as e:
            logger.error(f"Failed to initialize DynamoDB service: {e}")
            raise ExternalServiceException(str(e), "DynamoService")
    
    async def sanity_check(self) -> None:
        """Verify DynamoDB connection and table access.
        
        This method performs a simple test by attempting to access the table's
        status to verify that the service is properly initialized and can
        communicate with DynamoDB. If chat history is disabled, this check
        is skipped.
        
        Raises:
            ExternalServiceException: If the sanity check fails.
        """
        try:
            if settings.DISABLE_CHAT_HISTORY:
                logger.info("Chat history is disabled via environment variable")
                return
            # Try to describe the table
            self.table.table_status
            logger.info("DynamoDB sanity check passed")
        except ClientError as e:
            logger.error(f"DynamoDB sanity check failed: {e}")
            raise ExternalServiceException(str(e), "DynamoService")
    
    async def shutdown(self) -> None:
        """Clean up DynamoDB resources.
        
        This method is called during service shutdown. It releases the DynamoDB
        client and table resources by setting them to None.
        """
        self.client = None
        self.table = None
        logger.info("DynamoDB service shut down")
    
    def get_chat_history(self, table_name: str, session_id: str, history_size: int):
        """Retrieve chat history from DynamoDB.
        
        This method creates a new DynamoDBChatMessageHistory instance for the
        specified session. If chat history is disabled, it returns None.
        
        Args:
            table_name (str): The name of the DynamoDB table to use.
            session_id (str): The unique identifier for the chat session.
            history_size (int): The maximum number of messages to retrieve.
        
        Returns:
            DynamoDBChatMessageHistory: A chat history instance for the session.
            None: If chat history is disabled.
        
        Raises:
            ExternalServiceException: If there's an error retrieving the chat history.
        """
        try:
            if settings.DISABLE_CHAT_HISTORY:
                logger.info("retrieving history: Chat history is disabled via environment variable")
                return None
            return DynamoDBChatMessageHistory(
                table_name=table_name, 
                session_id=str(session_id), 
                history_size=history_size,
                # key= {
                #     "PK": "session_id::0",
                #     "SK": "timestamp",
                # }
                )
        except Exception as e:
            logger.error(f"Error retrieving chat history from DynamoDB: {e}")
            raise ExternalServiceException(str(e), "DynamoService")
    
    def use_history(self, func, *args, **kwargs):
        """Execute a function on the chat history with error handling.
        
        This method provides a wrapper around chat history operations to handle
        errors consistently and respect the disabled state. If chat history is
        disabled, the function is not executed.
        
        Args:
            func (callable): The function to execute on the chat history.
            *args: Positional arguments to pass to the function.
            **kwargs: Keyword arguments to pass to the function.
        
        Returns:
            Any: The result of the function call, or None if chat history is disabled.
        
        Raises:
            ExternalServiceException: If there's an error executing the function.
        """
        try:
            if settings.DISABLE_CHAT_HISTORY:
                logger.info("using history: Chat history is disabled via environment variable")
                return
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error using chat history: {e}")
            raise ExternalServiceException(str(e), "DynamoService")
    
dynamo_service = DynamoService()