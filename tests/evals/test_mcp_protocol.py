"""MCP protocol compliance evals.

Validates that the server correctly implements the MCP protocol:
tool discovery, tool execution, resource access, and error handling.
"""

from __future__ import annotations

import pytest

from datasus_mcp.server import mcp
from tests.conftest import call_tool_text


def _extract_content_blocks(result):
    """Extract content blocks from FastMCP call_tool result (tuple or sequence)."""
    if isinstance(result, tuple):
        return result[0]
    return result


class TestProtocolLifecycle:
    """Verify MCP primitives work end-to-end."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_full_lifecycle_tools(self):
        """Complete lifecycle: list tools -> call tool -> verify response format."""
        tools = await mcp.list_tools()
        assert len(tools) > 0, "Server should expose at least one tool"

        tool = tools[0]
        assert tool.name, "Tool must have a name"
        assert tool.inputSchema, "Tool must have an inputSchema"

        result = await mcp.call_tool("list_available_data", {"system": "SIM"})
        blocks = _extract_content_blocks(result)
        assert len(blocks) > 0, "Tool call should return at least one content block"

        block = blocks[0]
        assert block.type == "text", "Content block type should be 'text'"
        assert len(block.text) > 0, "Content block text should be non-empty"

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_full_lifecycle_resources(self):
        """Complete lifecycle: list resources -> read resource -> verify content."""
        resources = await mcp.list_resources()
        assert len(resources) > 0, "Server should expose at least one resource"

        resource = resources[0]
        assert resource.uri, "Resource must have a URI"

        results = await mcp.read_resource(str(resource.uri))
        assert len(results) > 0, "Resource read should return content"

        content = results[0].content if hasattr(results[0], "content") else str(results[0])
        assert len(content) > 0, "Resource content should be non-empty"

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_full_lifecycle_prompts(self):
        """Complete lifecycle: list prompts -> get prompt -> verify content."""
        prompts = await mcp.list_prompts()
        assert len(prompts) > 0, "Server should expose at least one prompt"

        prompt = prompts[0]
        assert prompt.name, "Prompt must have a name"

        result = await mcp.get_prompt(
            "epidemiological_analysis", {"topic": "dengue"}
        )
        assert result.messages, "Prompt should return messages"
        assert len(result.messages) > 0


class TestToolResponseFormat:
    """Verify tool responses conform to MCP content block spec."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_successful_response_is_text_content(self):
        result = await mcp.call_tool("list_available_data", {"system": "SIM"})
        blocks = _extract_content_blocks(result)
        for block in blocks:
            assert block.type == "text"
            assert isinstance(block.text, str)
            assert len(block.text) > 10

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_error_response_is_still_text(self):
        """Even error responses should return text content blocks, not throw."""
        result = await mcp.call_tool("list_available_data", {"system": "NONEXISTENT"})
        blocks = _extract_content_blocks(result)
        assert len(blocks) > 0
        assert blocks[0].type == "text"
        assert "Unknown system" in blocks[0].text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_response_contains_markdown_formatting(self):
        """Output should use markdown for readability."""
        text = await call_tool_text("list_available_data", {"system": "SIM"})
        assert "##" in text or "**" in text, "Output should use markdown formatting"


class TestToolInputValidation:
    """Verify the tool validates inputs correctly."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_all_valid_systems_accepted(self):
        valid_systems = ["SIM", "SINASC", "SIH", "SIA", "SINAN", "CNES", "SI-PNI", "SISAB"]
        for sys_name in valid_systems:
            text = await call_tool_text("list_available_data", {"system": sys_name})
            assert "Unknown system" not in text, f"System {sys_name} was rejected"

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_all_valid_states_accepted(self):
        valid_states = ["SP", "RJ", "MG", "BA", "AM", "CE", "DF"]
        for state in valid_states:
            text = await call_tool_text("list_available_data", {"system": "SIM", "state": state})
            assert "Unknown state" not in text, f"State {state} was rejected"


class TestResourceContentFormat:
    """Verify resource content is well-formed."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_states_resource_lists_all_27(self):
        results = await mcp.read_resource("datasus://references/states")
        content = results[0].content if hasattr(results[0], "content") else str(results[0])

        state_count = content.count("**")
        assert state_count >= 27 * 2, (
            f"States resource should list all 27 states, found {state_count // 2} bold markers"
        )

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_systems_resource_lists_all_8(self):
        results = await mcp.read_resource("datasus://references/systems")
        content = results[0].content if hasattr(results[0], "content") else str(results[0])

        for system_name in ["SIM", "SINASC", "SIH", "SIA", "SINAN", "CNES", "SI-PNI", "SISAB"]:
            assert system_name in content, f"Systems resource missing {system_name}"
