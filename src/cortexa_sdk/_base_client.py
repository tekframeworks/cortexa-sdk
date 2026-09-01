"""
_base_client.py

Purpose:
    The "transport layer" of the SDK. Everything about HOW requests are
    sent over HTTP lives here: connection pooling, headers, timeouts,
    retries, and turning bad HTTP responses into Python exceptions.

    Nothing in this file knows about /api/core/invoke specifically --
    that endpoint-specific logic lives in resources/response.py. This file
    only knows how to send a POST request and handle the response.

Contains:
    - BaseClient       : synchronous transport, used by `with Cortexa(...)`
    - AsyncBaseClient   : async transport, used by `async with AsyncCortexa(...)`
    - _raise_for_status : shared helper mapping HTTP status codes -> exceptions

Used by:
    - _client.py -> Cortexa and AsyncCortexa inherit from these classes
"""

from __future__ import annotations

import asyncio
import time
from typing import Any, cast

import httpx

from ._exceptions import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
)

# -----------------------------------------------------------------------
# This is the ONLY place the Cortexa Core server address lives.
#
# The SDK is designed so end users NEVER see, type, or configure this --
# they only ever provide an api_key. This hardcoded URL is what makes
# `Cortexa(api_key="your_api_key")` work with no other arguments.
#
# When Cortexa Core is deployed to production, update this ONE line
# (e.g. to "https://api.cortexa.ai") and every SDK user picks up the new
# address automatically on their next `pip install --upgrade cortexa`,
# without changing a single line of their own code.
# -----------------------------------------------------------------------
CORTEXA_CORE_BASE_URL = "http://127.0.0.1:8000/"

DEFAULT_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 2

# Status codes worth retrying automatically (transient errors)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _raise_for_status(resp: httpx.Response) -> None:
    """
    Inspects an HTTP response and raises the matching CortexaError
    subclass if the status code indicates failure. No-op on 2xx.
    """
    if resp.status_code < 400:
        return

    body = resp.text
    status = resp.status_code

    if status == 401:
        raise AuthenticationError("Invalid or missing API key", status, body)
    if status == 403:
        raise PermissionDeniedError(
            "API key does not have permission for this action", status, body
        )
    if status == 404:
        raise NotFoundError("The requested resource was not found", status, body)
    if status in (400, 422):
        raise BadRequestError(f"Request validation failed: {body}", status, body)
    if status == 429:
        raise RateLimitError("Rate limit exceeded, please slow down", status, body)
    if status >= 500:
        raise InternalServerError(f"Cortexa server error: {body}", status, body)

    raise APIStatusError(f"Unexpected API error {status}: {body}", status, body)


class BaseClient:
    """
    Synchronous HTTP transport used by the `Cortexa` client.

    Note: base_url is intentionally NOT a parameter here. It is fixed to
    CORTEXA_CORE_BASE_URL so that SDK users can never accidentally (or
    deliberately) point the client at a different server. Only internal
    SDK code and tests should ever construct this with a custom URL,
    via the private `_base_url_override` argument.
    """

    def __init__(
        self,
        api_key: str,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        _base_url_override: str | None = None,
    ):
        self.api_key = api_key
        self.base_url = (_base_url_override or CORTEXA_CORE_BASE_URL).rstrip("/")
        self.max_retries = max_retries
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self._headers(),
            timeout=timeout,
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def post(self, path: str, json: dict[str, Any]) -> dict[str, Any]:
        """
        Sends a POST request with automatic retry on transient failures
        (connection errors, 429, 5xx), using simple exponential backoff.
        """
        last_error: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                resp = self._client.post(path, json=json)
            except httpx.RequestError as e:
                last_error = APIConnectionError(
                    f"Could not connect to {self.base_url}: {e}"
                )
                if attempt < self.max_retries:
                    time.sleep(2**attempt)
                    continue
                raise last_error from e

            if (
                resp.status_code in RETRYABLE_STATUS_CODES
                and attempt < self.max_retries
            ):
                time.sleep(2**attempt)
                continue

            _raise_for_status(resp)
            return cast(dict[str, Any], resp.json())  # Success 200 response

        # Should be unreachable, but keeps type checkers happy
        raise last_error or APIConnectionError("Request failed after retries")

    def close(self) -> None:
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class AsyncBaseClient:
    """
    Asynchronous HTTP transport used by the `AsyncCortexa` client.

    Same note as BaseClient above: base_url is fixed internally and is
    not part of the public constructor signature.
    """

    def __init__(
        self,
        api_key: str,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        _base_url_override: str | None = None,
    ):
        self.api_key = api_key
        self.base_url = (_base_url_override or CORTEXA_CORE_BASE_URL).rstrip("/")
        self.max_retries = max_retries
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self._headers(),
            timeout=timeout,
        )

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def post(self, path: str, json: dict[str, Any]) -> dict[str, Any]:
        last_error: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                resp = await self._client.post(path, json=json)
            except httpx.RequestError as e:
                last_error = APIConnectionError(
                    f"Could not connect to {self.base_url}: {e}"
                )
                if attempt < self.max_retries:
                    await asyncio.sleep(2**attempt)
                    continue
                raise last_error from e

            if (
                resp.status_code in RETRYABLE_STATUS_CODES
                and attempt < self.max_retries
            ):
                await asyncio.sleep(2**attempt)
                continue

            _raise_for_status(resp)
            return cast(dict[str, Any], resp.json())  # Success 200 response

        raise last_error or APIConnectionError("Request failed after retries")

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()
