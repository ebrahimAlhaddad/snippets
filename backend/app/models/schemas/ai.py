from typing import Any, Literal, Optional
from pydantic import BaseModel
    ### implementation sanitized for privacy ###


class AssistantRequest(BaseModel):
    messages: list[FrontendMessage]
    context_map: Optional[dict[str, Any]] = {}
    payload_a: Optional[str] = None
    payload_b: Optional[str] = None

    ### implementation sanitized for privacy ###
