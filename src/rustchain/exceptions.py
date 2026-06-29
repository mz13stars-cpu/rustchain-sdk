"""RustChain Python SDK — pip-installable API Client for RustChain blockchain."""

from typing import Optional

__version__ = "0.1.0"


class RustChainError(Exception):
    """Base exception for RustChain SDK errors."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        self.status_code = status_code
        super().__init__(message)


class RustChainAuthError(RustChainError):
    """Raised on authentication/authorization failures (401/403)."""
    pass


class RustChainNotFoundError(RustChainError):
    """Raised when a resource is not found (404)."""
    pass


class RustChainRateLimitError(RustChainError):
    """Raised when rate limit is exceeded (429)."""
    pass


class RustChainServerError(RustChainError):
    """Raised on server errors (5xx)."""
    pass
