"""Correctness evals for query tools with mocked realistic data.

These tests verify the full pipeline from tool call to formatted output,
ensuring aggregation logic, ICD-10 decoding, and formatting are all correct.
"""

from __future__ import annotations

from unittest.mock import patch

import pandas as pd
import pytest

from tests.conftest import call_tool_text


@pytest.fixture
def realistic_mortality_df() -> pd.DataFrame:
    """DataFrame simulating realistic SP mortality data distribution."""
    causes = (
        ["I219"] * 120  # acute MI
        + ["I64"] * 80  # stroke
        + ["J189"] * 60  # pneumonia
        + ["C349"] * 50  # lung cancer
        + ["E149"] * 40  # diabetes
        + ["J449"] * 30  # COPD
        + ["A90"] * 10   # dengue
    )
    return pd.DataFrame({
        "CAUSABAS": causes,
        "SEXO": ([1, 2] * 195)[:390],
        "IDADE": [465] * 390,
        "CODMUNRES": ["3550308"] * 390,
    })


@pytest.fixture
def realistic_births_df() -> pd.DataFrame:
    """DataFrame simulating realistic SINASC data (57% cesarean rate)."""
    n = 1000
    cesarean_count = 570
    vaginal_count = n - cesarean_count
    return pd.DataFrame({
        "PARTO": [2] * cesarean_count + [1] * vaginal_count,
        "SEXO": ([1, 2] * 500)[:n],
        "PESO": [3200] * n,
    })


class TestMortalityQueryAccuracy:
    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_top_cause_is_cardiovascular(self, realistic_mortality_df):
        """The most frequent cause should be I219 (heart attack)."""
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=realistic_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality", {"state": "SP", "year": 2022}
            )
            lines = text.split("\n")
            # First data row (after header) should be I219
            data_lines = [line for line in lines if "| 1 |" in line]
            assert len(data_lines) > 0
            assert "I219" in data_lines[0]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_icd10_descriptions_present(self, realistic_mortality_df):
        """Output should include decoded ICD-10 descriptions, not just codes."""
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=realistic_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality", {"state": "SP", "year": 2022}
            )
            assert "infarto" in text.lower()

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_is_accurate(self, realistic_mortality_df):
        """Total records should match the DataFrame length."""
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=realistic_mortality_df,
        ):
            text = await call_tool_text(
                "query_mortality", {"state": "SP", "year": 2022}
            )
            assert "390" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_sex_filter_reduces_count(self, realistic_mortality_df):
        with patch(
            "datasus_mcp.tools.mortality._client.download_data",
            return_value=realistic_mortality_df,
        ):
            text_all = await call_tool_text(
                "query_mortality", {"state": "SP", "year": 2022}
            )
            text_male = await call_tool_text(
                "query_mortality",
                {"state": "SP", "year": 2022, "sex": "M"},
            )
            assert "390" in text_all
            assert "195" in text_male


class TestBirthsQueryAccuracy:
    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_cesarean_rate_in_range(self, realistic_births_df):
        """Brazilian cesarean rate is typically 40-70%."""
        with patch(
            "datasus_mcp.tools.births._client.download_data",
            return_value=realistic_births_df,
        ):
            text = await call_tool_text(
                "query_births", {"state": "SP", "year": 2022}
            )
            assert "57.0%" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_both_delivery_types_present(self, realistic_births_df):
        with patch(
            "datasus_mcp.tools.births._client.download_data",
            return_value=realistic_births_df,
        ):
            text = await call_tool_text(
                "query_births", {"state": "SP", "year": 2022}
            )
            assert "Vaginal" in text
            assert "Cesáreo" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_accurate(self, realistic_births_df):
        with patch(
            "datasus_mcp.tools.births._client.download_data",
            return_value=realistic_births_df,
        ):
            text = await call_tool_text(
                "query_births", {"state": "SP", "year": 2022}
            )
            assert "1.000" in text
