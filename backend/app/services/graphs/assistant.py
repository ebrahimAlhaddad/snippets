"""Stateful streaming orchestration service.

This module implements a state-based conversation flow using LangGraph for managing
AI interactions, payload production, and execution feedback handling.

The module implements:
- State management for generation process
- LLM interaction and payload generation
- Execution and validation loops
- Error handling and recovery
- Chat history management
"""

from typing import TypedDict, Optional, AsyncGenerator, Any
import json
from uuid import UUID, uuid4
from langchain.schema import HumanMessage
from langgraph.graph import StateGraph, START, END
from app.settings import settings
from app.services.graphs.utils import extract_payloads
from app.external.claude import claude_service
from app.external.dynamo import dynamo_service
from app.services.graphs.prompts import CONDENSED_PROMPT, REGENERATE_PROMPT
from app.logger import logger
from app.external.redis import RedisService
from pydantic import BaseModel
from langchain.output_parsers import PydanticOutputParser


# =========================
# graph state
# =========================
class AgentState(TypedDict):
    """State management for generation process.
    
    This class defines the structure of the state object that is passed between
    nodes in the conversation graph. It maintains all necessary information for
    the workflow process, including payloads, execution results, and chat history.
    The graph will navigate between nodes passing this state around for nodes to use and update
    
    Attributes:
        execution_id: Unique identifier for execution.
        session_id: User session identifier.
        prompt: Current user input.
        chat_history: List of chat messages for context.
        response_buffer: Accumulated AI response.
        payload_b: Secondary payload.
        payload_a: Primary payload.
        execution_logs: Logs from execution.
        validation_passed: Whether validation passed.
        error_logs: List of error messages.
        info_logs: List of informational messages.
        context_map: Generic context structure.
        loop_count: Number of regeneration attempts.
    """
    execution_id: str
    session_id: UUID
    prompt: str
    ### implementation sanitized for privacy ###


class RegenerateState(BaseModel):
    """Model for regeneration decision.
    
    This class represents the decision made by the LLM about whether to
    regenerate payloads based on execution results.
    
    Attributes:
        regenerate: Whether to regenerate.
    """
    regenerate: bool

output_parser = PydanticOutputParser(pydantic_object=RegenerateState)

# =========================
# nodes
# =========================
async def llm_node(state: AgentState) -> AsyncGenerator[AgentState, None]:
    """Process user input and generate AI response with payloads.
    
    This node handles the interaction with the LLM, including:
    - Processing user input
    - Managing chat history
    - Streaming AI responses
    - Extracting payload blocks from responses
    
    Args:
        state: Current state of the generation process.
        
    Yields:
        AgentState: Updated state after each processing step.
    """
    history = state["chat_history"]
    # process and add user message to history
    execution_logs = state.get("execution_logs", [])
    # If there are execution logs, allow a regeneration pass.
    if execution_logs and len(execution_logs) > 0:
        prompt = CONDENSED_PROMPT.format(
            user_input=state["prompt"], 
            context_map=json.dumps(state["context_map"]),
            error_logs="\n".join(state.get("error_logs", [])),  # Join the list into a string
            info_logs="\n".join(state.get("info_logs", [])),  # Join the list into a string
            old_payload_a=state.get("payload_a", ""),
        )
    else:
        prompt = CONDENSED_PROMPT.format(
            user_input=state["prompt"], 
            context_map=state["context_map"],
            old_payload_a="",         
            info_logs=""
        )
    # update and use chat history if available
        ### implementation sanitized for privacy ###


    # stream from within node
    response_buffer = ""
    async for chunk in claude_service.safe_stream(payload):
        token = chunk.content
        response_buffer += token
        state["response_buffer"] = response_buffer
        yield state  # yield intermediate state to SSE
    # Extract payload blocks from accumulated response.
    payloads = extract_payloads(response_buffer)
    state["payload_b"] = payloads.get("payload_b")
    yield state
    # add ai response to history if available
        ### implementation sanitized for privacy ###


### implementation sanitized for privacy ###


async def wait_for_result_node(state: AgentState) -> AsyncGenerator[AgentState, None]:
    """Wait for execution results and validate output.
    
    This node:
    - Retrieves execution results from Redis
    - Validates the execution output
    - Decides whether to regenerate payloads
    - Updates state with validation results
    
    Args:
        state: Current state of the generation process.
        
    Yields:
        AgentState: Updated state with validation results.
    """
    redis_service = RedisService()
    # this will wait for the frontend execution results
    execution_logs = await redis_service.get_code_result(state["execution_id"])
    ### implementation sanitized for privacy ###
    try:
        payload = [HumanMessage(content=prompt)]
        response = await claude_service.safe_invoke(payload)
        parsed_output = output_parser.parse(response.content)
        logger.info(f"Parsed decision: {parsed_output}")
    except Exception as e:
        logger.error(f"Error requesting LLM to determine whether to re-generate, defaulting to false: {e}")
        parsed_output = RegenerateState(regenerate=False)
    ### implementation sanitized for privacy ###

    yield state

# =========================
# compile graph
# =========================

def compile_graph():
    """Compile the conversation graph.
    
    This function creates and configures the state graph that defines the
    conversation flow. It sets up nodes, edges, and conditional logic for
    the generation process.
    
    Returns:
        Compiled graph ready for execution.
    """
    graph = StateGraph(AgentState)
    graph.add_node("llm_node", llm_node)
    graph.add_node("step_execution_node", step_execution_node)
    graph.add_node("wait_for_result_node", wait_for_result_node)

    graph.add_edge(START, "llm_node")

    def decide_post_llm(state: AgentState) -> str:
        """Decide next step after LLM processing.
        
        This function determines whether to proceed with execution
        based on payload and context availability.
        
        Args:
            state: Current state of the generation process.
            
        Returns:
            str: Next node to execute or END.
        """
        ### implementation sanitized for privacy ###

        if has_payloads:
            if not has_context:
                logger.info("Skipping execution due to missing context.")
                return END
            
        logger.info("Requesting execution")
        return "step_execution_node"
    
    ### implementation sanitized for privacy ###


    def decide_after_result_node(state: AgentState) -> str:
        """Decide next step after execution.
        
        This function determines whether to regenerate payloads based on
        validation results and loop count.
        
        Args:
            state: Current state of the generation process.
            
        Returns:
            str: Next node to execute or END.
        """
            ### implementation sanitized for privacy ###

    graph.add_conditional_edges(
        "wait_for_result_node",
        decide_after_result_node,
        path_map={"llm_node": "llm_node", END: END}
    )
    return graph.compile()


app = compile_graph()

# =========================
# event generator
# =========================
async def event_generator(session_id: UUID, ### implementation sanitized for privacy ###
):
    """Generate events for the frontend.
    
        ### implementation sanitized for privacy ###

        
    Yields:
        str: JSON-encoded events for the frontend.
    """
    # retrieve chat history from dynamo
    history = dynamo_service.use_history(### implementation sanitized for privacy ###
)

    ### implementation sanitized for privacy ###


    async for chunk, metadata in app.astream(initial_state, stream_mode=["messages", "updates"]):
        ### implementation sanitized for privacy ###

        elif chunk == "updates":
            llm_node_state = metadata.get("llm_node", {})
            # Payload blocks parsed, update frontend.
            if llm_node_state.get("payload_b") or llm_node_state.get("payload_a"):
                # Parsing has happened!
                yield json.dumps({
                 ### implementation sanitized for privacy ###
                }) + "\n\n"
            # request execution from frontend
            step_execution_node_state = metadata.get("step_execution_node", {})
            if step_execution_node_state:
                ### implementation sanitized for privacy ###

                yield json.dumps({
                       ### implementation sanitized for privacy ###
                }) + "\n\n"
