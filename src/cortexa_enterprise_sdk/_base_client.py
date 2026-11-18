"""
_base_client.py

Shared HTTP transport for synchronous and asynchronous SDK clients.
"""

import asyncio
import time
from types import TracebackType
from typing import Self, cast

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

DEFAULT_BASE_URL = "https://app.cortexaenterprise.ai"
DEFAULT_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 2


class _ClientBase:
    """Shared configuration and HTTP error handling."""

    def __init__(
        self,
        app_id: str,
        client_secret: str,
        llm_config_id: str,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        if not all((app_id, client_secret, llm_config_id)):
            raise ValueError(
                "App ID, Client Secret, and LLM Config ID must be provided."
            )
        if max_retries < 0:
            raise ValueError("max_retries cannot be negative.")

        self.app_id = app_id
        self.client_secret = client_secret
        self.llm_config_id = llm_config_id
        self.max_retries = max_retries
        self.base_url = base_url.rstrip("/")

    @property
    def ws_base_url(self) -> str:
        """Derive secure WebSocket URL from the HTTP base URL."""
        if self.base_url.startswith("https://"):
            return "wss://" + self.base_url[8:]
        if self.base_url.startswith("http://"):
            return "wss://" + self.base_url[7:]
        return f"wss://{self.base_url}"

    def _default_headers(self) -> dict[str, str]:
        return {
            "App-ID": self.app_id,
            "Client-Secret": self.client_secret,
            "LLM-Config-ID": self.llm_config_id,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        """Map HTTP responses to SDK exceptions."""
        status = response.status_code

        if response.is_success:
            return

        body = response.text
        message = f"HTTP {status}: {body}"

        errors = {
            400: BadRequestError,
            401: AuthenticationError,
            403: PermissionDeniedError,
            404: NotFoundError,
            422: BadRequestError,
            429: RateLimitError,
        }

        error_type = errors.get(status)

        if error_type:
            raise error_type(message, status_code=status, response_body=body)

        if 500 <= status < 600:
            raise InternalServerError(message, status_code=status, response_body=body)

        raise APIStatusError(message, status_code=status, response_body=body)


class BaseClient(_ClientBase):
    """Synchronous HTTP transport."""

    def __init__(self, *args, timeout: float = DEFAULT_TIMEOUT, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self._default_headers(),
            timeout=timeout,
        )

    def _request(self, method: str, path: str, **kwargs) -> dict[str, object]:
        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.request(method, path, **kwargs)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                if attempt == self.max_retries:
                    raise APIConnectionError(
                        f"Connection failed to '{self.base_url}': {exc}"
                    ) from exc
            else:
                if (
                    response.status_code in (429, 500, 501, 502, 503, 504)
                    and attempt < self.max_retries
                ):
                    time.sleep(0.5 * (2**attempt))
                    continue

                self._raise_for_status(response)
                return cast(dict[str, object], response.json())

            time.sleep(0.5 * (2**attempt))

        raise APIConnectionError(f"Connection failed to '{self.base_url}'")

    def get(self, path: str) -> dict[str, object]:
        return self._request("GET", path)

    def post(self, path: str, json: dict[str, object]) -> dict[str, object]:
        return self._request("POST", path, json=json)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()


class AsyncBaseClient(_ClientBase):
    """Asynchronous HTTP transport."""

    def __init__(self, *args, timeout: float = DEFAULT_TIMEOUT, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self._default_headers(),
            timeout=timeout,
        )

    async def _request(self, method: str, path: str, **kwargs) -> dict[str, object]:
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.request(method, path, **kwargs)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                if attempt == self.max_retries:
                    raise APIConnectionError(
                        f"Connection failed to '{self.base_url}': {exc}"
                    ) from exc
            else:
                if (
                    response.status_code in (429, 500, 501, 502, 503, 504)
                    and attempt < self.max_retries
                ):
                    await asyncio.sleep(0.5 * (2**attempt))
                    continue

                self._raise_for_status(response)
                return cast(dict[str, object], response.json())

            await asyncio.sleep(0.5 * (2**attempt))

        raise APIConnectionError(f"Connection failed to '{self.base_url}'")

    async def get(self, path: str) -> dict[str, object]:
        return await self._request("GET", path)

    async def post(self, path: str, json: dict[str, object]) -> dict[str, object]:
        return await self._request("POST", path, json=json)

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.close()
