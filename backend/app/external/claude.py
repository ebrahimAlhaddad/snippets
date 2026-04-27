from langchain_anthropic import ChatAnthropic
from app.external.base import ExternalService
from app.settings import settings
from app.logger import logger
from langchain.schema import HumanMessage, BaseMessage
from langchain_core.messages.utils import trim_messages, count_tokens_approximately
from app.exceptions.exceptions import ExternalServiceException

class ClaudeService(ExternalService):
    """Service for interacting with Anthropic's Claude language model.
    
    This service provides a wrapper around the Claude language model, offering both
    streaming and non-streaming interfaces for text generation. It handles message
    trimming, token counting, and error handling for Claude API interactions.
    
    The service maintains two model instances:
    - A streaming model for real-time text generation
    - A non-streaming model for single-shot completions
    
    Attributes:
        chat_model (ChatAnthropic): The streaming Claude model instance.
        chat_model_invoke (ChatAnthropic): The non-streaming Claude model instance.
    """
    
    def __init__(self):
        """Initialize the Claude service with empty model instances."""
        self.chat_model = None
        self.chat_model_invoke = None
    
    @staticmethod
    def trim_and_log(messages: list[BaseMessage], **kwargs) -> list[BaseMessage]:
        """Trim messages to fit within token limits and log any truncation.
        
        This method ensures that the input messages fit within the model's context window
        by trimming messages according to the specified strategy. It logs information
        about any truncation that occurs.
        
        Args:
            messages (list[BaseMessage]): The list of messages to trim.
            **kwargs: Additional arguments passed to trim_messages, including:
                - token_counter: Function to count tokens
                - max_tokens: Maximum number of tokens allowed
                - strategy: How to trim messages ("last" by default)
                - include_system: Whether to keep system messages
                - start_on: Message type to start with
                - end_on: Message types to end with
                - allow_partial: Whether to allow partial message inclusion
        
        Returns:
            list[BaseMessage]: The trimmed list of messages.
        """
        trimmed = trim_messages(messages, **kwargs)

        if len(trimmed) != len(messages) or len(trimmed[0].content) < len(messages[0].content):
            logger.info(f"Trim safeguard reduced model input to fit max tokens: {settings.MAX_TOKENS}. Length of messages: {len(messages)}. Length of trimmed messages: {len(trimmed)}")
        return trimmed
    
    async def safe_stream(self, messages: list[BaseMessage]):
        """Stream text generation from Claude with proper error handling.
        
        This method provides a safe way to stream text generation from Claude,
        handling message trimming and error cases. It yields chunks of generated
        text as they become available.
        
        Args:
            messages (list[BaseMessage]): The list of messages to send to Claude.
        
        Yields:
            AIMessageChunk: Chunks of generated text as they become available.
        
        Raises:
            ExternalServiceException: If there's an error during streaming.
        """
        trimmed = ClaudeService.trim_and_log(
            messages,
            token_counter=count_tokens_approximately,
            max_tokens=settings.MAX_TOKENS,
            strategy="last",
            include_system=True,         # Keeps any system message at the front
            start_on="human",           # Ensures history starts on a human message
            end_on=("human", "tool"),   # Ensures it ends on a human or tool message
            allow_partial=True          # Allows partial inclusion of the message if needed
        )
        try:
            async for chunk in self.chat_model.astream(trimmed):
                yield chunk
        except Exception as e:
            logger.error(f"Error streaming from Claude: {e}")
            raise ExternalServiceException(str(e), "ClaudeService")
    
    async def safe_invoke(self, messages: list[BaseMessage]):
        """Get a single completion from Claude with proper error handling.
        
        This method provides a safe way to get a single text completion from Claude,
        handling message trimming and error cases. It returns the complete response
        once it's available.
        
        Args:
            messages (list[BaseMessage]): The list of messages to send to Claude.
        
        Returns:
            AIMessage: The complete response from Claude.
        
        Raises:
            ExternalServiceException: If there's an error during invocation.
        """
        trimmed = ClaudeService.trim_and_log(
            messages,
            token_counter=count_tokens_approximately,
            max_tokens=settings.MAX_TOKENS,
            strategy="last",
            include_system=True,         # Keeps any system message at the front
            start_on="human",           # Ensures history starts on a human message
            end_on=("human", "tool"),   # Ensures it ends on a human or tool message
            allow_partial=True          # Allows partial inclusion of the message if needed
        )
        try:
            response = await self.chat_model_invoke.ainvoke(trimmed)
            return response
        except Exception as e:
            logger.error(f"Error invoking Claude: {e}")
            raise ExternalServiceException(str(e), "ClaudeService")
        
    async def startup(self):
        """Initialize the Claude chat model.
        
        This method initializes both the streaming and non-streaming Claude model
        instances with the configured model name and API key.
        
        Raises:
            ExternalServiceException: If initialization fails.
        """
        logger.info("Starting up Claude Service")
        try:
            self.chat_model = ChatAnthropic(
                model=settings.CLAUDE_MODEL,
                anthropic_api_key=settings.ANTHROPIC_API_KEY,
                streaming=True
            )
            self.chat_model_invoke = ChatAnthropic(
                model=settings.CLAUDE_MODEL,
                anthropic_api_key=settings.ANTHROPIC_API_KEY,
                streaming=False
            )
            logger.info("Claude Service started successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Claude chat model: {str(e)}")
            raise ExternalServiceException(str(e), "ClaudeService")

    async def sanity_check(self):
        """Verify the Claude service is working correctly.
        
        This method performs a simple test by sending a "Hello" message to Claude
        to verify that the service is properly initialized and can communicate
        with the API.
        
        Raises:
            ExternalServiceException: If the sanity check fails.
        """
        logger.info("Sanity checking Claude Service")
        try:
            # Try a simple message to verify the service
            response = await self.chat_model.ainvoke([HumanMessage(content="Hello")])
            logger.info("Claude Service sanity check completed")
        except Exception as e:
            logger.error(f"Claude Service sanity check failed: {e}")
            raise ExternalServiceException(str(e), "ClaudeService")

    async def shutdown(self):
        """Clean up resources.
        
        This method is called during service shutdown. Since the LangChain chat model
        doesn't require explicit cleanup, this method primarily logs the shutdown event.
        """
        logger.info("Shutting down Claude Service")
        # No cleanup needed for LangChain chat model
        logger.info("Claude Service shutdown completed")

# provide service as singleton
claude_service = ClaudeService()
