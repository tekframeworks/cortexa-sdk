"""
cortexa/__init__.py

Purpose:
    This is the "front door" of the package. Everything an SDK user should
    be able to import directly from `cortexa` (instead of digging into
    submodules) gets re-exported here:

        from cortexa_sdk import CortexaClient, AsyncCortexa, AuthenticationError

    This is exactly the same pattern used by the official `openai` package.
"""

from ._client import AsyncCortexaClient, CortexaClient
from ._version import __version__

Cortexa = CortexaClient
AsyncCortexa = AsyncCortexaClient
from ._exceptions import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    CortexaError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
)
from .types.live import LiveConnectConfig, LiveServerContent, LiveServerResponse
from .types.request import PrismRequest, SessionMetadata
from .types.response import PrismResponse

__all__ = [
    "APIConnectionError",
    "APIStatusError",
    "AsyncCortexa",
    "AsyncCortexaClient",
    "AuthenticationError",
    "BadRequestError",
    "Cortexa",
    "CortexaClient",
    "CortexaError",
    "InternalServerError",
    "LiveConnectConfig",
    "LiveServerContent",
    "LiveServerResponse",
    "NotFoundError",
    "PermissionDeniedError",
    "PrismRequest",
    "PrismResponse",
    "RateLimitError",
    "SessionMetadata",
    "__version__",
]
