"""Steerlly SDK for Python.

Official Python SDK for the Steerlly Agent Orchestration Platform.

Usage:
    from steerlly import Steerlly
    
    client = Steerlly(api_key="sk_live_xxx")
    
    session = client.sessions.create(feature="support", user_id="user_123")
    for event in client.messages.stream(session.id, "Hello!"):
        print(event.content, end="")
"""

from steerlly.client import Steerlly, AsyncSteerlly
from steerlly.types import (
    Session,
    SessionStatus,
    Message,
    StreamEvent,
)
from steerlly.exceptions import (
    SteerllyError,
    AuthenticationError,
    APIError,
    RateLimitError,
    NotFoundError,
)

__version__ = "0.1.0"

__all__ = [
    "Steerlly",
    "AsyncSteerlly",
    "Session",
    "SessionStatus",
    "Message",
    "StreamEvent",
    "SteerllyError",
    "AuthenticationError",
    "APIError",
    "RateLimitError",
    "NotFoundError",
]
