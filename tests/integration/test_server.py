"""Integration tests for MCP server protocol compliance.

Uses FastMCP's direct async API methods (list_tools, call_tool, etc.)
for in-process testing without subprocess or network overhead.
"""

from __future__ import annotations

import pytest

from datasus_mcp.server import mcp


class TestServerToolDiscovery:
    """Verify the server exposes tools correctly."""

    @pytest.mark.asyncio
    async def test_server_has_tools(self):
        tools = await mcp.list_tools()
        tool_names = [t.name for t in tools]
        assert "list_available_data" in tool_names
        assert "query_mortality" in tool_names
        assert "query_births" in tool_names
        assert "lookup_icd10" in tool_names
        assert "lookup_municipality" in tool_names

    @pytest.mark.asyncio
    async def test_list_available_data_schema(self):
        tools = await mcp.list_tools()
        tool = next(t for t in tools if t.name == "list_available_data")

        schema = tool.inputSchema
        assert "system" in schema["properties"]
        assert "state" in schema["properties"]
        assert "year" in schema["properties"]

        required = schema.get("required", [])
        assert "system" in required

    @pytest.mark.asyncio
    async def test_tool_has_description(self):
        tools = await mcp.list_tools()
        tool = next(t for t in tools if t.name == "list_available_data")
        assert tool.description
        assert "DATASUS" in tool.description


class TestServerResourceDiscovery:
    """Verify the server exposes resources correctly."""

    @pytest.mark.asyncio
    async def test_server_has_resources(self):
        resources = await mcp.list_resources()
        uris = [str(r.uri) for r in resources]
        assert "datasus://references/states" in uris
        assert "datasus://references/systems" in uris
        assert "datasus://references/icd10/chapters" in uris

    @pytest.mark.asyncio
    async def test_states_resource_content(self):
        results = await mcp.read_resource("datasus://references/states")
        assert len(results) > 0
        content = results[0].content if hasattr(results[0], "content") else str(results[0])
        assert "SP" in content
        assert "São Paulo" in content
        assert "RJ" in content

    @pytest.mark.asyncio
    async def test_systems_resource_content(self):
        results = await mcp.read_resource("datasus://references/systems")
        assert len(results) > 0
        content = results[0].content if hasattr(results[0], "content") else str(results[0])
        assert "SIM" in content
        assert "Mortality" in content
        assert "SINASC" in content


class TestServerPromptDiscovery:
    """Verify the server exposes prompts correctly."""

    @pytest.mark.asyncio
    async def test_server_has_prompts(self):
        prompts = await mcp.list_prompts()
        prompt_names = [p.name for p in prompts]
        assert "epidemiological_analysis" in prompt_names

    @pytest.mark.asyncio
    async def test_prompt_has_description(self):
        prompts = await mcp.list_prompts()
        prompt = next(p for p in prompts if p.name == "epidemiological_analysis")
        assert prompt.description
