"""Shared test fixtures for the DATASUS MCP server test suite."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from datasus_mcp.domain.models import DataCoverage, DataFile
from datasus_mcp.infrastructure.datasus_client import DatasusClient
from datasus_mcp.server import mcp


async def call_tool_text(name: str, args: dict) -> str:
    """Call an MCP tool and return the text content as a string.

    FastMCP.call_tool returns (content_blocks, is_error) tuple.
    content_blocks is a list of TextContent objects.
    """
    result = await mcp.call_tool(name, args)
    content_blocks = result[0] if isinstance(result, tuple) else result
    if isinstance(content_blocks, list):
        return content_blocks[0].text
    return content_blocks.text


@pytest.fixture
def mock_datasus_client() -> DatasusClient:
    """A DatasusClient with mocked PySUS calls for offline testing."""
    client = MagicMock(spec=DatasusClient)

    client.list_files.return_value = [
        DataFile(system="SIM", group="DO", state="SP", year=2022, filename="DOSP2022.dbc"),
        DataFile(system="SIM", group="DO", state="SP", year=2022, filename="DOSP2022_2.dbc"),
    ]

    client.get_coverage.return_value = DataCoverage(
        system="SIM",
        states=["SP", "RJ", "MG"],
        years=[2020, 2021, 2022],
        description="Test coverage",
    )

    return client


@pytest.fixture
def sample_data_files() -> list[DataFile]:
    """A small set of DataFile objects for testing."""
    return [
        DataFile(system="SIM", group="DO", state="SP", year=2022, filename="DOSP2022.dbc"),
        DataFile(system="SIM", group="DO", state="RJ", year=2022, filename="DORJ2022.dbc"),
        DataFile(system="SINASC", group="DN", state="SP", year=2021, filename="DNSP2021.dbc"),
    ]
