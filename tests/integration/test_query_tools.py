"""Integration tests for query tools with mocked DataFrames."""

from __future__ import annotations

from unittest.mock import patch

import pandas as pd
import pytest

from tests.conftest import call_tool_text


@pytest.fixture
def mock_mortality_df() -> pd.DataFrame:
    """Mocked SIM DataFrame with realistic column names."""
    return pd.DataFrame({
        "CAUSABAS": ["I219"] * 50 + ["J189"] * 30 + ["A90"] * 10 + ["X99"] * 5,
        "SEXO": [1, 2] * 47 + [1],
        "IDADE": [460] * 95,
        "CODMUNRES": ["3550308"] * 95,
    })


@pytest.fixture
def mock_births_df() -> pd.DataFrame:
    """Mocked SINASC DataFrame with realistic column names."""
    return pd.DataFrame({
        "PARTO": [1] * 40 + [2] * 60,
        "SEXO": [1, 2] * 50,
        "PESO": [3200] * 100,
        "CODMUNRES": ["3550308"] * 100,
    })


class TestQueryMortalityTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self, mock_mortality_df):
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=mock_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality", {"state": "SP", "year": 2022}
            )
            assert "I219" in text
            assert "Mortality" in text
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "query_mortality", {"state": "XX", "year": 2022}
        )
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_sex_filter(self, mock_mortality_df):
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=mock_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality",
                {"state": "SP", "year": 2022, "sex": "M"},
            )
            assert "Mortality" in text

    @pytest.mark.asyncio
    async def test_icd10_prefix_filter(self, mock_mortality_df):
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=mock_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality",
                {"state": "SP", "year": 2022, "cause_icd10": "I21"},
            )
            assert "I219" in text
            # Should not contain J189 since we filtered by I21 prefix
            assert "J189" not in text


class TestQueryBirthsTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self, mock_births_df):
        with patch(
            "datasus_mcp.tools.births._client.download_data",
            return_value=mock_births_df,
        ):
            text = await call_tool_text(
                "query_births", {"state": "SP", "year": 2022}
            )
            assert "Births" in text
            assert "Vaginal" in text or "Cesáreo" in text
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "query_births", {"state": "XX", "year": 2022}
        )
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_delivery_type_filter(self, mock_births_df):
        with patch(
            "datasus_mcp.tools.births._client.download_data",
            return_value=mock_births_df,
        ):
            text = await call_tool_text(
                "query_births",
                {"state": "SP", "year": 2022, "delivery_type": "vaginal"},
            )
            assert "Births" in text


class TestLookupICD10Tool:
    @pytest.mark.asyncio
    async def test_exact_code_lookup(self):
        text = await call_tool_text(
            "lookup_icd10", {"code": "I219"}
        )
        assert "I219" in text
        assert "infarto" in text.lower()

    @pytest.mark.asyncio
    async def test_search_by_term(self):
        text = await call_tool_text(
            "lookup_icd10", {"search_term": "dengue"}
        )
        assert "A90" in text
        assert "dengue" in text.lower()

    @pytest.mark.asyncio
    async def test_no_args_returns_error(self):
        text = await call_tool_text("lookup_icd10", {})
        assert "provide" in text.lower()


class TestLookupMunicipalityTool:
    @pytest.mark.asyncio
    async def test_exact_code_lookup(self):
        text = await call_tool_text(
            "lookup_municipality", {"code": "3550308"}
        )
        assert "São Paulo" in text

    @pytest.mark.asyncio
    async def test_search_by_name(self):
        text = await call_tool_text(
            "lookup_municipality", {"search_term": "São Paulo"}
        )
        assert "3550308" in text

    @pytest.mark.asyncio
    async def test_no_args_returns_error(self):
        text = await call_tool_text("lookup_municipality", {})
        assert "provide" in text.lower()
