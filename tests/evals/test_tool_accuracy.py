"""Correctness evals: verify tool outputs match expected values.

These tests validate that the MCP tool layer produces correct,
human-readable output consistent with the underlying DATASUS data.
"""

from __future__ import annotations

import json

import pytest

from datasus_mcp.domain.models import BRAZILIAN_STATES, SYSTEMS
from datasus_mcp.infrastructure.datasus_client import DatasusClient
from datasus_mcp.server import mcp
from tests.conftest import call_tool_text


class TestListAvailableDataAccuracy:
    """Verify list_available_data returns accurate system metadata."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_sim_metadata_accuracy(self):
        """SIM output should contain accurate metadata from the registry."""
        text = await call_tool_text("list_available_data", {"system": "SIM"})

        assert "Mortality Information System" in text
        assert "Sistema de Informação sobre Mortalidade" in text
        assert "1996" in text
        assert "2024" in text
        assert "DO" in text
        assert "Declaração de Óbito" in text or "Death Declaration" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_sinasc_metadata_accuracy(self):
        """SINASC output should contain accurate birth system metadata."""
        text = await call_tool_text("list_available_data", {"system": "SINASC"})

        assert "Live Births" in text
        assert "Nascidos Vivos" in text
        assert "DN" in text
        assert "1996" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_all_systems_have_required_metadata_fields(self):
        """Every system's output should include name, description, coverage, and groups."""
        for system_name in SYSTEMS:
            text = await call_tool_text("list_available_data", {"system": system_name})
            info = SYSTEMS[system_name]

            assert info.full_name_en in text, (
                f"{system_name}: missing English name '{info.full_name_en}'"
            )
            assert str(info.coverage_start) in text, (
                f"{system_name}: missing coverage_start {info.coverage_start}"
            )

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_state_filter_shows_state_name(self):
        """When filtering by state, the output should include the full state name."""
        for uf, name in [("SP", "São Paulo"), ("RJ", "Rio de Janeiro"), ("MG", "Minas Gerais")]:
            text = await call_tool_text("list_available_data", {"system": "SIM", "state": uf})
            assert name in text, f"Output missing state name '{name}' for UF={uf}"


class TestCoverageResourceAccuracy:
    """Verify the coverage resource returns correct data."""

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_sim_coverage_has_all_states(self):
        results = await mcp.read_resource("datasus://systems/SIM/coverage")
        content = results[0].content if hasattr(results[0], "content") else str(results[0])
        data = json.loads(content)

        assert data["system"] == "SIM"
        assert len(data["states"]) == 27
        assert 2022 in data["years"]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_coverage_years_match_registry(self):
        for system_name in ["SIM", "SINASC"]:
            info = SYSTEMS[system_name]
            results = await mcp.read_resource(f"datasus://systems/{system_name}/coverage")
            content = results[0].content if hasattr(results[0], "content") else str(results[0])
            data = json.loads(content)

            assert data["years"][0] == info.coverage_start
            assert data["years"][-1] == info.coverage_end


class TestDatasusClientAccuracy:
    """Verify the DatasusClient adapter returns correct data."""

    @pytest.mark.eval
    def test_get_coverage_returns_all_states(self):
        client = DatasusClient()
        coverage = client.get_coverage("SIM")

        assert coverage.system == "SIM"
        assert len(coverage.states) == 27
        for uf in BRAZILIAN_STATES:
            assert uf in coverage.states

    @pytest.mark.eval
    def test_get_coverage_years_match_system_info(self):
        client = DatasusClient()

        for system_name in ["SIM", "SINASC", "SIH"]:
            info = SYSTEMS[system_name]
            coverage = client.get_coverage(system_name)

            assert coverage.years[0] == info.coverage_start
            assert coverage.years[-1] == info.coverage_end
            assert len(coverage.years) == info.coverage_end - info.coverage_start + 1
