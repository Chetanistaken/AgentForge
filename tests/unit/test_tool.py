
import httpx
import pytest

from agentforge.core.exceptions import (
    DuplicateToolError,
    ToolConfigurationError,
    ToolExecutionError,
    ToolNotFoundError,
    ToolValidationError,
)
from agentforge.tools import (
    CalculatorTool,
    FileSystemTool,
    HTTPTool,
    SearchResult,
    ToolRegistry,
    WebSearchTool,
)

# --------------------------------------------------
# Calculator tests
# --------------------------------------------------


@pytest.mark.asyncio
async def test_calculator_addition():
    tool = CalculatorTool()

    result = await tool.execute({"expression": "10 + 20"})

    assert result.success is True
    assert result.output == 30.0


@pytest.mark.asyncio
async def test_calculator_complex_expression():
    tool = CalculatorTool()

    result = await tool.execute({
        "expression": "(10 + 5) * 2"
    })

    assert result.output == 30.0


@pytest.mark.asyncio
async def test_calculator_power():
    tool = CalculatorTool()

    result = await tool.execute({"expression": "2 ** 3"})

    assert result.output == 8.0


@pytest.mark.asyncio
async def test_calculator_blocks_unsafe_expression():
    tool = CalculatorTool()

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "expression": "__import__('os')"
        })


@pytest.mark.asyncio
async def test_calculator_blocks_division_by_zero():
    tool = CalculatorTool()

    with pytest.raises(ToolExecutionError):
        await tool.execute({"expression": "10 / 0"})


# --------------------------------------------------
# Filesystem tests
# --------------------------------------------------


@pytest.mark.asyncio
async def test_filesystem_write_and_read(tmp_path):
    tool = FileSystemTool(tmp_path / "workspace")

    await tool.execute({
        "operation": "write",
        "path": "notes.txt",
        "content": "AgentForge test",
    })

    result = await tool.execute({
        "operation": "read",
        "path": "notes.txt",
    })

    assert result.success is True
    assert result.output == "AgentForge test"


@pytest.mark.asyncio
async def test_filesystem_list_directory(tmp_path):
    tool = FileSystemTool(tmp_path / "workspace")

    await tool.execute({
        "operation": "write",
        "path": "notes.txt",
        "content": "Hello",
    })

    result = await tool.execute({
        "operation": "list",
        "path": ".",
    })

    assert "notes.txt" in result.output


@pytest.mark.asyncio
async def test_filesystem_blocks_path_traversal(tmp_path):
    tool = FileSystemTool(tmp_path / "workspace")

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "operation": "read",
            "path": "../../outside.txt",
        })


@pytest.mark.asyncio
async def test_filesystem_rejects_invalid_operation(tmp_path):
    tool = FileSystemTool(tmp_path / "workspace")

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "operation": "delete",
            "path": "notes.txt",
        })


# --------------------------------------------------
# HTTP tests
# --------------------------------------------------


@pytest.mark.asyncio
async def test_http_successful_get_request():
    async def handler(request):
        return httpx.Response(
            200,
            json={"message": "Hello AgentForge"},
        )

    transport = httpx.MockTransport(handler)

    tool = HTTPTool(
        allowed_hosts={"example.com"},
        transport=transport,
    )

    result = await tool.execute({
        "method": "GET",
        "url": "https://example.com",
    })

    assert result.success is True
    assert result.output["status_code"] == 200
    assert "Hello AgentForge" in result.output["body"]


@pytest.mark.asyncio
async def test_http_blocks_private_ip():
    tool = HTTPTool()

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "method": "GET",
            "url": "http://127.0.0.1",
        })


@pytest.mark.asyncio
async def test_http_blocks_disallowed_host():
    tool = HTTPTool(
        allowed_hosts={"example.com"},
    )

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "method": "GET",
            "url": "https://google.com",
        })


@pytest.mark.asyncio
async def test_http_rejects_unsupported_method():
    tool = HTTPTool()

    with pytest.raises(ToolValidationError):
        await tool.execute({
            "method": "DELETE",
            "url": "https://example.com",
        })


@pytest.mark.asyncio
async def test_http_enforces_response_size_limit():
    async def handler(request):
        return httpx.Response(
            200,
            content=b"A" * 100,
        )

    tool = HTTPTool(
        allowed_hosts={"example.com"},
        max_response_size=20,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ToolExecutionError):
        await tool.execute({
            "method": "GET",
            "url": "https://example.com",
        })


# --------------------------------------------------
# Web Search tests
# --------------------------------------------------


class FakeSearchProvider:
    async def search(
        self,
        query: str,
        max_results: int,
    ) -> list[SearchResult]:
        return [
            SearchResult(
                title="Python Documentation",
                url="https://docs.python.org/",
                snippet="Official Python documentation.",
            ),
            SearchResult(
                title="Python Tutorial",
                url="https://docs.python.org/3/tutorial/",
                snippet="Python programming tutorial.",
            ),
        ]


@pytest.mark.asyncio
async def test_web_search_success():
    tool = WebSearchTool(
        provider=FakeSearchProvider(),
    )

    result = await tool.execute({
        "query": "Python programming",
        "max_results": 2,
    })

    assert result.success is True
    assert len(result.output) == 2
    assert result.output[0]["title"] == "Python Documentation"


@pytest.mark.asyncio
async def test_web_search_limits_results():
    tool = WebSearchTool(
        provider=FakeSearchProvider(),
    )

    result = await tool.execute({
        "query": "Python",
        "max_results": 1,
    })

    assert len(result.output) == 1


@pytest.mark.asyncio
async def test_web_search_requires_provider():
    tool = WebSearchTool()

    with pytest.raises(ToolConfigurationError):
        await tool.execute({"query": "Python"})


@pytest.mark.asyncio
async def test_web_search_rejects_empty_query():
    tool = WebSearchTool(
        provider=FakeSearchProvider(),
    )

    with pytest.raises(ToolValidationError):
        await tool.execute({"query": ""})


# --------------------------------------------------
# Tool Registry tests
# --------------------------------------------------


def test_registry_register_and_get():
    registry = ToolRegistry()
    tool = CalculatorTool()

    registry.register(tool)

    assert registry.get("calculator") is tool


def test_registry_rejects_duplicate_tools():
    registry = ToolRegistry()

    registry.register(CalculatorTool())

    with pytest.raises(DuplicateToolError):
        registry.register(CalculatorTool())


def test_registry_rejects_unknown_tool():
    registry = ToolRegistry()

    with pytest.raises(ToolNotFoundError):
        registry.get("unknown")


def test_registry_unregister():
    registry = ToolRegistry()
    registry.register(CalculatorTool())

    registry.unregister("calculator")

    assert len(registry) == 0


def test_registry_lists_tools():
    registry = ToolRegistry()

    registry.register(CalculatorTool())
    registry.register(WebSearchTool())

    assert set(registry.list_names()) == {
        "calculator",
        "web_search",
    }
