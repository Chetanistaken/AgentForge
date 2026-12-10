
from dataclasses import dataclass
from typing import Any, Protocol

from agentforge.core.exceptions import (
    ToolConfigurationError,
    ToolExecutionError,
    ToolValidationError,
)
from agentforge.tools.base import BaseTool, ToolResult


@dataclass
class SearchResult:
    """Represents a single web search result."""

    title: str
    url: str
    snippet: str = ""


class SearchProvider(Protocol):
    """Interface that all web search providers must implement."""

    async def search(
        self,
        query: str,
        max_results: int,
    ) -> list[SearchResult]:
        """Search the web and return normalized results."""
        ...


class WebSearchTool(BaseTool):
    """Searches the web through an injected search provider."""

    name = "web_search"
    description = (
        "Searches the web and returns relevant pages and summaries."
    )
    required_permissions = frozenset({"network"})

    def __init__(
        self,
        provider: SearchProvider | None = None,
    ) -> None:
        self.provider = provider
        super().__init__()

    def validate_arguments(
        self,
        arguments: dict[str, Any],
    ) -> None:
        """Validate search arguments."""

        super().validate_arguments(arguments)

        allowed_keys = {"query", "max_results"}

        if not set(arguments).issubset(allowed_keys):
            raise ToolValidationError(
                "Unsupported web search arguments."
            )

        if "query" not in arguments:
            raise ToolValidationError(
                "A search query is required."
            )

        query = arguments["query"]

        if not isinstance(query, str) or not query.strip():
            raise ToolValidationError(
                "Search query must be a non-empty string."
            )

        if len(query) > 500:
            raise ToolValidationError(
                "Search query cannot exceed 500 characters."
            )

        max_results = arguments.get("max_results", 5)

        if (
            isinstance(max_results, bool)
            or not isinstance(max_results, int)
            or not 1 <= max_results <= 20
        ):
            raise ToolValidationError(
                "max_results must be an integer between 1 and 20."
            )

    async def execute(
        self,
        arguments: dict[str, Any],
    ) -> ToolResult:
        """Execute a web search."""

        self.validate_arguments(arguments)

        if self.provider is None:
            raise ToolConfigurationError(
                "No web search provider has been configured."
            )

        query = arguments["query"].strip()
        max_results = arguments.get("max_results", 5)

        try:
            results = await self.provider.search(
                query=query,
                max_results=max_results,
            )

            if not isinstance(results, list):
                raise ToolExecutionError(
                    "Search provider returned an invalid response."
                )

            normalized_results = []

            for result in results:
                if not isinstance(result, SearchResult):
                    raise ToolExecutionError(
                        "Search provider returned an invalid result."
                    )

                normalized_results.append(
                    {
                        "title": result.title,
                        "url": result.url,
                        "snippet": result.snippet,
                    }
                )

            return ToolResult(
                tool_name=self.name,
                success=True,
                output=normalized_results[:max_results],
                metadata={
                    "query": query,
                    "result_count": len(normalized_results[:max_results]),
                },
            )

        except ToolExecutionError:
            raise

        except Exception as exc:
            raise ToolExecutionError(
                f"Web search failed: {type(exc).__name__}"
            ) from exc
