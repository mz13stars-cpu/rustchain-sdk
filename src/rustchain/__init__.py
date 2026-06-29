"""RustChain SDK — Python API Client for RustChain blockchain."""

from .client import RustChainClient
from .exceptions import (
    RustChainAuthError,
    RustChainError,
    RustChainNotFoundError,
    RustChainRateLimitError,
    RustChainServerError,
)

__version__ = "0.1.0"
__all__ = [
    "RustChainClient",
    "RustChainError",
    "RustChainAuthError",
    "RustChainNotFoundError",
    "RustChainRateLimitError",
    "RustChainServerError",
]
