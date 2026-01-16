"""Session types."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class SessionStatus(str, Enum):
    """Session status."""
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"
    ERROR = "error"


@dataclass
class Session:
    """A conversation session."""
    
    id: str
    feature_id: str
    external_user_id: str
    status: SessionStatus
    turn_count: int
    total_tokens: int
    created_at: datetime
    has_credentials: bool = False
    
    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """Create Session from API response dict."""
        return cls(
            id=data["id"],
            feature_id=data["feature_id"],
            external_user_id=data["external_user_id"],
            status=SessionStatus(data["status"]),
            turn_count=data.get("turn_count", 0),
            total_tokens=data.get("total_tokens", 0),
            created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")),
            has_credentials=data.get("has_credentials", False),
        )
