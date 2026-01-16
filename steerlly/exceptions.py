"""Steerlly SDK exceptions."""

from typing import Optional


class SteerllyError(Exception):
    """Base exception for all Steerlly SDK errors."""
    
    def __init__(self, message: str = "An error occurred"):
        self.message = message
        super().__init__(self.message)


class APIError(SteerllyError):
    """Error returned by the Steerlly API."""
    
    def __init__(
        self,
        message: str,
        status_code: int,
        error_code: Optional[str] = None,
        retryable: bool = False,
        retry_after: Optional[int] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.retryable = retryable
        self.retry_after = retry_after
    
    def __str__(self) -> str:
        if self.error_code:
            return f"[{self.error_code}] {self.message} (HTTP {self.status_code})"
        return f"{self.message} (HTTP {self.status_code})"


class AuthenticationError(APIError):
    """Authentication failed - invalid or missing API key."""
    
    def __init__(self, message: str = "Invalid API key"):
        super().__init__(message=message, status_code=401)


class RateLimitError(APIError):
    """Rate limit exceeded."""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
    ):
        super().__init__(
            message=message,
            status_code=429,
            retryable=True,
            retry_after=retry_after,
        )


class NotFoundError(APIError):
    """Resource not found."""
    
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message=message, status_code=404)


class ValidationError(APIError):
    """Request validation failed."""
    
    def __init__(self, message: str = "Validation error"):
        super().__init__(message=message, status_code=400)


class ConnectionError(SteerllyError):
    """Failed to connect to the Steerlly API."""
    
    def __init__(self, message: str = "Failed to connect to API"):
        super().__init__(message)
