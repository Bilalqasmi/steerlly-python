"""Sessions resource."""

from typing import Optional

from steerlly._http import HTTPClient, AsyncHTTPClient
from steerlly.types import Session


class SessionsResource:
    """Manage conversation sessions (sync)."""
    
    def __init__(self, client: HTTPClient):
        self._client = client
    
    def create(
        self,
        feature: str,
        user_id: str,
    ) -> Session:
        """Create a new session.
        
        Args:
            feature: Feature ID (feat_xxx) or slug (e.g., "support-client")
            user_id: Your external user identifier
            
        Returns:
            Session: The created session
        """
        data = self._client.request(
            method="POST",
            path="/sessions/init",
            json_data={
                "feature_id": feature,
                "user_id": user_id,
                "reuse_active": False,
            },
        )
        return Session.from_dict(data)
    
    def get(self, session_id: str) -> Session:
        """Get session details.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session: Session details
        """
        data = self._client.request(
            method="GET",
            path=f"/sessions/{session_id}",
        )
        return Session.from_dict(data)
    
    def list(
        self,
        feature: str,
        user_id: str,
        status: Optional[str] = None,
    ) -> list[Session]:
        """List sessions for a user.
        
        Args:
            feature: Feature ID or slug
            user_id: Your external user identifier
            status: Optional status filter ("active", "completed", etc.)
            
        Returns:
            List of sessions
        """
        params = {
            "workflow_id": feature,  # API uses workflow_id for backwards compat
            "external_user_id": user_id,
        }
        if status:
            params["status_filter"] = status
        
        data = self._client.request(
            method="GET",
            path="/sessions",
            params=params,
        )
        return [Session.from_dict(s) for s in data.get("sessions", [])]


class AsyncSessionsResource:
    """Manage conversation sessions (async)."""
    
    def __init__(self, client: AsyncHTTPClient):
        self._client = client
    
    async def create(
        self,
        feature: str,
        user_id: str,
    ) -> Session:
        """Create a new session.
        
        Args:
            feature: Feature ID (feat_xxx) or slug (e.g., "support-client")
            user_id: Your external user identifier
            
        Returns:
            Session: The created session
        """
        data = await self._client.request(
            method="POST",
            path="/sessions/init",
            json_data={
                "feature_id": feature,
                "user_id": user_id,
                "reuse_active": False,
            },
        )
        return Session.from_dict(data)
    
    async def get(self, session_id: str) -> Session:
        """Get session details.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session: Session details
        """
        data = await self._client.request(
            method="GET",
            path=f"/sessions/{session_id}",
        )
        return Session.from_dict(data)
    
    async def list(
        self,
        feature: str,
        user_id: str,
        status: Optional[str] = None,
    ) -> list[Session]:
        """List sessions for a user.
        
        Args:
            feature: Feature ID or slug
            user_id: Your external user identifier
            status: Optional status filter ("active", "completed", etc.)
            
        Returns:
            List of sessions
        """
        params = {
            "workflow_id": feature,
            "external_user_id": user_id,
        }
        if status:
            params["status_filter"] = status
        
        data = await self._client.request(
            method="GET",
            path="/sessions",
            params=params,
        )
        return [Session.from_dict(s) for s in data.get("sessions", [])]
