"""Integration tests for tool execution via FastMCP async API."""

from __future__ import annotations

import pytest

from tests.conftest import call_tool_text


class TestListAvailableDataTool:
    """Test the list_available_data tool execution."""

    @pytest.mark.asyncio
    async def test_valid_system(self):
        text = await call_tool_text("list_available_data", {"system": "SIM"})
        assert "SIM" in text
        assert "Mortality" in text

    @pytest.mark.asyncio
    async def test_valid_system_with_state(self):
        text = await call_tool_text("list_available_data", {"system": "SIM", "state": "SP"})
        assert "SP" in text
        assert "São Paulo" in text

    @pytest.mark.asyncio
    async def test_valid_system_with_year(self):
        text = await call_tool_text("list_available_data", {"system": "SIM", "year": 2022})
        assert "2022" in text

    @pytest.mark.asyncio
    async def test_valid_system_with_state_and_year(self):
        text = await call_tool_text(
            "list_available_data", {"system": "SIM", "state": "RJ", "year": 2020}
        )
        assert "RJ" in text
        assert "2020" in text

    @pytest.mark.asyncio
    async def test_invalid_system_returns_error_message(self):
        text = await call_tool_text("list_available_data", {"system": "FAKE_SYSTEM"})
        assert "Unknown system" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error_message(self):
        text = await call_tool_text("list_available_data", {"system": "SIM", "state": "XX"})
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_year_out_of_range_returns_error_message(self):
        text = await call_tool_text("list_available_data", {"system": "SIM", "year": 1800})
        assert "outside" in text or "coverage range" in text

    @pytest.mark.asyncio
    async def test_all_systems_return_valid_output(self):
        """Every system should return a non-error response."""
        for system_name in ["SIM", "SINASC", "SIH", "SIA", "SINAN", "CNES", "SI-PNI", "SISAB"]:
            text = await call_tool_text("list_available_data", {"system": system_name})
            assert "Unknown system" not in text, f"System {system_name} was rejected"

    @pytest.mark.asyncio
    async def test_case_insensitive_system(self):
        text = await call_tool_text("list_available_data", {"system": "sim"})
        assert "SIM" in text
        assert "Mortality" in text

    @pytest.mark.asyncio
    async def test_case_insensitive_state(self):
        text = await call_tool_text("list_available_data", {"system": "SIM", "state": "sp"})
        assert "SP" in text
