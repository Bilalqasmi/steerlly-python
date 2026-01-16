"""Messages resource."""

from typing import AsyncIterator, Iterator, Optional

from steerlly._http import HTTPClient, AsyncHTTPClient
from steerlly.types import Message, StreamEvent, EventType
from steerlly.types.message import SendResponse


class MessagesResource:
    """Send and receive messages (sync)."""
    
    def __init__(self, client: HTTPClient):
        self._client = client
    
    def stream(
        self,
        session_id: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> Iterator[StreamEvent]:
        """Send a message and stream the response.
        
        Args:
            session_id: Session ID
            content: Message content
            metadata: Optional metadata
            
        Yields:
            StreamEvent: Events from the agent (chunks, tool calls, etc.)
        """
        json_data = {"content": content}
        if metadata:
            json_data["metadata"] = metadata
        
        for event_type, data in self._client.stream_sse(
            method="POST",
            path=f"/sessions/{session_id}/messages",
            json_data=json_data,
        ):
            yield StreamEvent.from_sse(event_type, data)
    
    def send(
        self,
        session_id: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> SendResponse:
        """Send a message and wait for complete response.
        
        Args:
            session_id: Session ID
            content: Message content
            metadata: Optional metadata
            
        Returns:
            SendResponse: Complete response with content and token count
        """
        full_content = ""
        total_tokens = 0
        tool_calls = []
        
        for event in self.stream(session_id, content, metadata):
            if event.type == EventType.CHUNK:
                full_content += event.content
            elif event.type == EventType.MESSAGE_COMPLETE:
                full_content = event.content
                total_tokens = event.tokens
            elif event.type == EventType.TOOL_CALL_END:
                tool_calls.append({
                    "name": event.tool_name,
                    "result": event.tool_result,
                })
            elif event.type == EventType.ERROR:
                from steerlly.exceptions import APIError
                raise APIError(
                    message=event.error_message or "Unknown error",
                    status_code=500,
                    error_code=event.error_code,
                )
        
        return SendResponse(
            content=full_content,
            tokens=total_tokens,
            tool_calls=tool_calls,
        )
    
    def history(self, session_id: str) -> list[Message]:
        """Get message history for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of messages in the conversation
        """
        data = self._client.request(
            method="GET",
            path=f"/sessions/{session_id}/messages",
        )
        return [Message.from_dict(m) for m in data.get("messages", [])]


class AsyncMessagesResource:
    """Send and receive messages (async)."""
    
    def __init__(self, client: AsyncHTTPClient):
        self._client = client
    
    async def stream(
        self,
        session_id: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> AsyncIterator[StreamEvent]:
        """Send a message and stream the response.
        
        Args:
            session_id: Session ID
            content: Message content
            metadata: Optional metadata
            
        Yields:
            StreamEvent: Events from the agent (chunks, tool calls, etc.)
        """
        json_data = {"content": content}
        if metadata:
            json_data["metadata"] = metadata
        
        async for event_type, data in self._client.stream_sse(
            method="POST",
            path=f"/sessions/{session_id}/messages",
            json_data=json_data,
        ):
            yield StreamEvent.from_sse(event_type, data)
    
    async def send(
        self,
        session_id: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> SendResponse:
        """Send a message and wait for complete response.
        
        Args:
            session_id: Session ID
            content: Message content
            metadata: Optional metadata
            
        Returns:
            SendResponse: Complete response with content and token count
        """
        full_content = ""
        total_tokens = 0
        tool_calls = []
        
        async for event in self.stream(session_id, content, metadata):
            if event.type == EventType.CHUNK:
                full_content += event.content
            elif event.type == EventType.MESSAGE_COMPLETE:
                full_content = event.content
                total_tokens = event.tokens
            elif event.type == EventType.TOOL_CALL_END:
                tool_calls.append({
                    "name": event.tool_name,
                    "result": event.tool_result,
                })
            elif event.type == EventType.ERROR:
                from steerlly.exceptions import APIError
                raise APIError(
                    message=event.error_message or "Unknown error",
                    status_code=500,
                    error_code=event.error_code,
                )
        
        return SendResponse(
            content=full_content,
            tokens=total_tokens,
            tool_calls=tool_calls,
        )
    
    async def history(self, session_id: str) -> list[Message]:
        """Get message history for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of messages in the conversation
        """
        data = await self._client.request(
            method="GET",
            path=f"/sessions/{session_id}/messages",
        )
        return [Message.from_dict(m) for m in data.get("messages", [])]
