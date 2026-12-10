
import ipaddress
from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit

import httpx

from agentforge.core.exceptions import (
    ToolExecutionError,
    ToolValidationError,
)
from agentforge.tools.base import BaseTool, ToolResult


class HTTPTool(BaseTool):
    """Makes restricted HTTP requests to external services."""

    name = "http"
    description = "Makes controlled GET and POST HTTP requests."
    required_permissions = frozenset({"network"})

    def __init__(
        self,
        allowed_hosts: set[str] | None = None,
        timeout: float = 10.0,
        max_response_size: int = 1_000_000,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError("Timeout must be positive.")

        if max_response_size <= 0:
            raise ValueError("Maximum response size must be positive.")

        self.allowed_hosts = (
            {host.lower().rstrip(".") for host in allowed_hosts}
            if allowed_hosts is not None
            else None
        )
        self.timeout = timeout
        self.max_response_size = max_response_size
        self.transport = transport

        super().__init__()

    def _validate_url(self, url: str) -> str:
        """Validate URL and reject obvious private destinations."""

        if not isinstance(url, str) or not url.strip():
            raise ToolValidationError("A valid URL is required.")

        try:
            parsed = urlsplit(url)
            hostname = parsed.hostname
        except ValueError as exc:
            raise ToolValidationError("Invalid URL.") from exc

        if parsed.scheme not in {"http", "https"} or not hostname:
            raise ToolValidationError(
                "Only HTTP and HTTPS URLs are supported."
            )

        if parsed.username is not None or parsed.password is not None:
            raise ToolValidationError(
                "URLs containing credentials are not allowed."
            )

        if parsed.fragment:
            raise ToolValidationError(
                "URL fragments are not allowed."
            )

        hostname = hostname.lower().rstrip(".")

        if hostname in {"localhost", "localhost.localdomain"}:
            raise ToolValidationError(
                "Localhost destinations are not allowed."
            )

        try:
            address = ipaddress.ip_address(hostname)
        except ValueError:
            address = None

        if address is not None and not address.is_global:
            raise ToolValidationError(
                "Private and non-public IP addresses are not allowed."
            )

        if (
            self.allowed_hosts is not None
            and hostname not in self.allowed_hosts
        ):
            raise ToolValidationError(
                "Destination host is not in the allowlist."
            )

        return url

    def validate_arguments(
        self,
        arguments: dict[str, Any],
    ) -> None:
        """Validate HTTP request arguments."""

        super().validate_arguments(arguments)

        method = arguments.get("method")

        if method not in {"GET", "POST"}:
            raise ToolValidationError(
                "Only GET and POST methods are supported."
            )

        expected_keys = {
            "method",
            "url",
            "headers",
            "params",
            "json",
        }

        if not set(arguments).issubset(expected_keys):
            raise ToolValidationError(
                "Unsupported HTTP request arguments."
            )

        if not {"method", "url"}.issubset(arguments):
            raise ToolValidationError(
                "Both method and url are required."
            )

        self._validate_url(arguments["url"])

        headers = arguments.get("headers", {})
        params = arguments.get("params", {})

        if not isinstance(headers, Mapping):
            raise ToolValidationError(
                "Headers must be a dictionary."
            )

        if not isinstance(params, Mapping):
            raise ToolValidationError(
                "Query parameters must be a dictionary."
            )

        if "json" in arguments and method != "POST":
            raise ToolValidationError(
                "JSON request bodies are only supported for POST."
            )

    async def execute(
        self,
        arguments: dict[str, Any],
    ) -> ToolResult:
        """Execute an HTTP request and return its response."""

        self.validate_arguments(arguments)

        method = arguments["method"]
        url = self._validate_url(arguments["url"])

        headers = arguments.get("headers", {})
        params = arguments.get("params", {})
        json_body = arguments.get("json")

        try:
            async with (
                httpx.AsyncClient(
                    timeout=self.timeout,
                    follow_redirects=False,
                    transport=self.transport,
                ) as client,
                client.stream(
                    method,
                    url,
                    headers=dict(headers),
                    params=dict(params),
                    json=json_body,
                ) as response,
            ):
                content = bytearray()

                async for chunk in response.aiter_bytes():
                    content.extend(chunk)

                    if len(content) > self.max_response_size:
                        raise ToolExecutionError(
                            "HTTP response exceeded the configured "
                            "size limit."
                        )

                response_content = bytes(content).decode(
                    response.encoding or "utf-8",
                    errors="replace",
                )

                return ToolResult(
                    tool_name=self.name,
                    success=200 <= response.status_code < 400,
                    output={
                        "status_code": response.status_code,
                        "headers": dict(response.headers),
                        "body": response_content,
                    },
                    metadata={
                        "method": method,
                        "status_code": response.status_code,
                    },
                )

        except httpx.HTTPError as exc:
            if isinstance(exc, httpx.TimeoutException):
                message = "HTTP request timed out."
            else:
                message = (
                    f"HTTP request failed: {type(exc).__name__}"
                )

            raise ToolExecutionError(message) from exc
