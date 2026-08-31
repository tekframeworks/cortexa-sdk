"""
_exceptions.py

Purpose:
    Defines every error the SDK can raise, as a clean hierarchy of Python
    exceptions instead of raw HTTP status codes. This lets SDK users write
    readable error handling like:

        try:
            interaction = client.interactions.create(query="Hello")
        except cortexa.AuthenticationError:
            print("Bad API key")
        except cortexa.RateLimitError:
            print("Slow down!")
        except cortexa.CortexaError as e:
            print("Something else went wrong:", e)

Hierarchy:
    CortexaError                (base for everything the SDK raises)
    ├── APIConnectionError      (couldn't reach the server at all)
    └── APIStatusError          (server responded, but with an error status)
        ├── AuthenticationError (HTTP 401 - bad/missing API key)
        ├── PermissionDeniedError (HTTP 403 - key valid but not allowed)
        ├── NotFoundError       (HTTP 404)
        ├── BadRequestError     (HTTP 400 / 422 - validation errors)
        └── RateLimitError      (HTTP 429 - too many requests)

Used by:
    - _base_client.py -> raises these based on HTTP response status codes
    - resources/response.py -> lets exceptions bubble up naturally
"""

from __future__ import annotations


class CortexaError(Exception):
    """Base class for all errors raised by the Cortexa SDK."""


class APIConnectionError(CortexaError):
    """
    Raised when the SDK could not reach the Cortexa server at all.

    Common causes:
        - Wrong base_url (e.g. server not running on 127.0.0.1:8000)
        - Network/firewall issues
        - DNS resolution failure
        - Request timed out before any response was received
    """


class APIStatusError(CortexaError):
    """
    Raised when the server responded, but with a non-2xx HTTP status code.

    Attributes:
        status_code (int): The HTTP status code returned by the server.
        response_body (str): The raw response body, useful for debugging.
    """

    def __init__(self, message: str, status_code: int, response_body: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(status_code={self.status_code}, message={str(self)!r})"


class AuthenticationError(APIStatusError):
    """Raised on HTTP 401 - the API key is missing or invalid."""


class PermissionDeniedError(APIStatusError):
    """Raised on HTTP 403 - the API key is valid but lacks permission."""


class NotFoundError(APIStatusError):
    """Raised on HTTP 404 - the requested resource/endpoint does not exist."""


class BadRequestError(APIStatusError):
    """Raised on HTTP 400 / 422 - the request payload failed validation."""


class RateLimitError(APIStatusError):
    """Raised on HTTP 429 - too many requests sent in a given time window."""


class InternalServerError(APIStatusError):
    """Raised on HTTP 5xx - something went wrong on the Cortexa server side."""
