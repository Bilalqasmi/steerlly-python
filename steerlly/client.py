"""Steerlly SDK client."""

from typing import Optional

from steerlly._http import HTTPClient, AsyncHTTPClient, DEFAULT_BASE_URL
from steerlly.resources import (
    SessionsResource,
    AsyncSessionsResource,
    MessagesResource,
    AsyncMessagesResource,
)


class Steerlly:
    """Steerlly SDK client (synchronous).
    
    Usage:
        client = Steerlly(api_key="sk_live_xxx")
        
        session = client.sessions.create(feature="support", user_id="user_123")
        for event in client.messages.stream(session.id, "Hello!"):
            print(event.content, end="")
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ):
        """Initialize the Steerlly client.
        
        Args:
            api_key: Your Steerlly API key (sk_live_xxx or sk_test_xxx)
            base_url: API base URL (default: https://api.steerlly.com)
            timeout: Request timeout in seconds (default: 30)
        """
        self._http = HTTPClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )
        
        self.sessions = SessionsResource(self._http)
        self.messages = MessagesResource(self._http)
    
    def close(self) -> None:
        """Close the HTTP client."""
        self._http.close()
    
    def __enter__(self) -> "Steerlly":
        return self
    
    def __exit__(self, *args) -> None:
        self.close()


class AsyncSteerlly:
    """Steerlly SDK client (asynchronous).
    
    Usage:
        async with AsyncSteerlly(api_key="sk_live_xxx") as client:
            session = await client.sessions.create(feature="support", user_id="user_123")
            async for event in client.messages.stream(session.id, "Hello!"):
                print(event.content, end="")
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ):
        """Initialize the async Steerlly client.
        
        Args:
            api_key: Your Steerlly API key (sk_live_xxx or sk_test_xxx)
            base_url: API base URL (default: https://api.steerlly.com)
            timeout: Request timeout in seconds (default: 30)
        """
        self._http = AsyncHTTPClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )
        
        self.sessions = AsyncSessionsResource(self._http)
        self.messages = AsyncMessagesResource(self._http)
    
    async def close(self) -> None:
        """Close the HTTP client."""
        await self._http.close()
    
    async def __aenter__(self) -> "AsyncSteerlly":
        return self
    
    async def __aexit__(self, *args) -> None:
        await self.close()
