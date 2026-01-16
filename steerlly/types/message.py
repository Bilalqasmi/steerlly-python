"""Message types."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional


class EventType(str, Enum):
    """Stream event types."""
    CHUNK = "chunk"
    MESSAGE_COMPLETE = "message_complete"
    TOOL_CALL_START = "tool_call_start"
    TOOL_CALL_END = "tool_call_end"
    APPROVAL = "approval"
    ERROR = "error"


@dataclass
class StreamEvent:
    """A streaming event from the agent."""
    
    type: EventType
    content: str = ""
    tool_name: Optional[str] = None
    tool_arguments: Optional[dict] = None
    tool_result: Optional[Any] = None
    tokens: int = 0
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    
    @classmethod
    def from_sse(cls, event_type: str, data: dict) -> "StreamEvent":
        """Create StreamEvent from SSE event."""
        try:
            etype = EventType(event_type)
        except ValueError:
            etype = EventType.CHUNK
        
        return cls(
            type=etype,
            content=data.get("content", ""),
            tool_name=data.get("tool_name"),
            tool_arguments=data.get("arguments"),
            tool_result=data.get("result"),
            tokens=data.get("tokens", 0),
            error_code=data.get("error_code"),
            error_message=data.get("error"),
        )


@dataclass
class Message:
    """A message in a conversation."""
    
    role: str  # "user" or "assistant"
    content: str
    created_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        """Create Message from API response dict."""
        created_at = None
        if "created_at" in data:
            created_at = datetime.fromisoformat(data["created_at"].replace("Z", "+00:00"))
        
        return cls(
            role=data["role"],
            content=data["content"],
            created_at=created_at,
        )


@dataclass
class SendResponse:
    """Response from sending a message (non-streaming)."""
    
    content: str
    tokens: int = 0
    tool_calls: list[dict] = field(default_factory=list)
