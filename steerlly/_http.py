"""HTTP client for Steerlly API."""

import json
from typing import Any, AsyncIterator, Iterator, Optional

import httpx

from steerlly.exceptions import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)


DEFAULT_BASE_URL = "https://api.steerlly.com"
DEFAULT_TIMEOUT = 30.0
SSE_TIMEOUT = 300.0  # 5 minutes for streaming


class HTTPClient:
    """Synchronous HTTP client."""
    
    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._client = httpx.Client(timeout=timeout)
    
    def _headers(self) -> dict[str, str]:
        return {
            "X-API-Key": self._api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    def _handle_error(self, response: httpx.Response) -> None:
        """Handle HTTP error responses."""
        try:
            data = response.json()
            message = data.get("detail", response.text)
        except Exception:
            message = response.text or f"HTTP {response.status_code}"
        
        if response.status_code == 401:
            raise AuthenticationError(message)
        elif response.status_code == 404:
            raise NotFoundError(message)
        elif response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                message,
                retry_after=int(retry_after) if retry_after else None,
            )
        elif response.status_code == 400:
            raise ValidationError(message)
        else:
            raise APIError(
                message=message,
                status_code=response.status_code,
            )
    
    def request(
        self,
        method: str,
        path: str,
        json_data: Optional[dict] = None,
        params: Optional[dict] = None,
    ) -> dict[str, Any]:
        """Make an HTTP request."""
        url = f"{self._base_url}{path}"
        
        try:
            response = self._client.request(
                method=method,
                url=url,
                headers=self._headers(),
                json=json_data,
                params=params,
            )
        except httpx.ConnectError as e:
            raise ConnectionError(f"Failed to connect to {self._base_url}: {e}")
        except httpx.TimeoutException:
            raise ConnectionError(f"Request timed out after {self._timeout}s")
        
        if not response.is_success:
            self._handle_error(response)
        
        if response.status_code == 204:
            return {}
        
        return response.json()
    
    def stream_sse(
        self,
        method: str,
        path: str,
        json_data: Optional[dict] = None,
    ) -> Iterator[tuple[str, dict]]:
        """Stream SSE events."""
        url = f"{self._base_url}{path}"
        headers = self._headers()
        headers["Accept"] = "text/event-stream"
        
        try:
            with self._client.stream(
                method=method,
                url=url,
                headers=headers,
                json=json_data,
                timeout=SSE_TIMEOUT,
            ) as response:
                if not response.is_success:
                    # Read the full response for error handling
                    response.read()
                    self._handle_error(response)
                
                event_type = ""
                data_buffer = ""
                
                for line in response.iter_lines():
                    if line.startswith("event:"):
                        event_type = line[6:].strip()
                    elif line.startswith("data:"):
                        data_buffer = line[5:].strip()
                    elif line == "" and event_type and data_buffer:
                        try:
                            data = json.loads(data_buffer)
                            yield event_type, data
                        except json.JSONDecodeError:
                            pass
                        event_type = ""
                        data_buffer = ""
                        
        except httpx.ConnectError as e:
            raise ConnectionError(f"Failed to connect to {self._base_url}: {e}")
        except httpx.TimeoutException:
            raise ConnectionError("Stream timed out")
    
    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()


class AsyncHTTPClient:
    """Asynchronous HTTP client."""
    
    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._client = httpx.AsyncClient(timeout=timeout)
    
    def _headers(self) -> dict[str, str]:
        return {
            "X-API-Key": self._api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    
    def _handle_error(self, response: httpx.Response) -> None:
        """Handle HTTP error responses."""
        try:
            data = response.json()
            message = data.get("detail", response.text)
        except Exception:
            message = response.text or f"HTTP {response.status_code}"
        
        if response.status_code == 401:
            raise AuthenticationError(message)
        elif response.status_code == 404:
            raise NotFoundError(message)
        elif response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                message,
                retry_after=int(retry_after) if retry_after else None,
            )
        elif response.status_code == 400:
            raise ValidationError(message)
        else:
            raise APIError(
                message=message,
                status_code=response.status_code,
            )
    
    async def request(
        self,
        method: str,
        path: str,
        json_data: Optional[dict] = None,
        params: Optional[dict] = None,
    ) -> dict[str, Any]:
        """Make an HTTP request."""
        url = f"{self._base_url}{path}"
        
        try:
            response = await self._client.request(
                method=method,
                url=url,
                headers=self._headers(),
                json=json_data,
                params=params,
            )
        except httpx.ConnectError as e:
            raise ConnectionError(f"Failed to connect to {self._base_url}: {e}")
        except httpx.TimeoutException:
            raise ConnectionError(f"Request timed out after {self._timeout}s")
        
        if not response.is_success:
            self._handle_error(response)
        
        if response.status_code == 204:
            return {}
        
        return response.json()
    
    async def stream_sse(
        self,
        method: str,
        path: str,
        json_data: Optional[dict] = None,
    ) -> AsyncIterator[tuple[str, dict]]:
        """Stream SSE events."""
        url = f"{self._base_url}{path}"
        headers = self._headers()
        headers["Accept"] = "text/event-stream"
        
        try:
            async with self._client.stream(
                method=method,
                url=url,
                headers=headers,
                json=json_data,
                timeout=SSE_TIMEOUT,
            ) as response:
                if not response.is_success:
                    await response.aread()
                    self._handle_error(response)
                
                event_type = ""
                data_buffer = ""
                
                async for line in response.aiter_lines():
                    if line.startswith("event:"):
                        event_type = line[6:].strip()
                    elif line.startswith("data:"):
                        data_buffer = line[5:].strip()
                    elif line == "" and event_type and data_buffer:
                        try:
                            data = json.loads(data_buffer)
                            yield event_type, data
                        except json.JSONDecodeError:
                            pass
                        event_type = ""
                        data_buffer = ""
                        
        except httpx.ConnectError as e:
            raise ConnectionError(f"Failed to connect to {self._base_url}: {e}")
        except httpx.TimeoutException:
            raise ConnectionError("Stream timed out")
    
    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()
