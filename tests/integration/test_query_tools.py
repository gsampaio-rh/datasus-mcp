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


class TestQueryHospitalizationsTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self):
        mock_df = pd.DataFrame({
            "DIAG_PRINC": ["I219"] * 30 + ["J189"] * 20,
            "SEXO": [1, 2] * 25,
            "DIAS_PERM": [5] * 30 + [7] * 20,
            "VAL_TOT": [1500.0] * 30 + [2000.0] * 20,
        })
        with patch(
            "datasus_mcp.tools.hospitalizations._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_hospitalizations", {"state": "SP", "year": 2022}
            )
            assert "Hospitalizations" in text
            assert "I219" in text
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "query_hospitalizations", {"state": "XX", "year": 2022}
        )
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_diagnosis_filter(self):
        mock_df = pd.DataFrame({
            "DIAG_PRINC": ["I219"] * 30 + ["J189"] * 20,
            "SEXO": [1, 2] * 25,
            "DIAS_PERM": [5] * 50,
            "VAL_TOT": [1500.0] * 50,
        })
        with patch(
            "datasus_mcp.tools.hospitalizations._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_hospitalizations",
                {"state": "SP", "year": 2022, "diagnosis_icd10": "I21"},
            )
            assert "I219" in text
            assert "J189" not in text


class TestSearchFacilitiesTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self):
        mock_df = pd.DataFrame({
            "TP_UNID": [5] * 10 + [2] * 30,
            "FANTASIA": ["HOSP GERAL"] * 10 + ["UBS CENTRAL"] * 30,
            "CODUFMUN": ["3550308"] * 40,
        })
        with patch(
            "datasus_mcp.tools.facilities._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "search_facilities", {"state": "SP", "year": 2022}
            )
            assert "facilities" in text.lower()
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "search_facilities", {"state": "XX", "year": 2022}
        )
        assert "Unknown state" in text


class TestQueryDiseasesTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self):
        mock_df = pd.DataFrame({
            "CLASSI_FIN": [1] * 40 + [2] * 20,
            "EVOLUCAO": [1] * 50 + [2] * 5 + [9] * 5,
            "CS_SEXO": ["M", "F"] * 30,
            "ID_AGRAVO": ["A90"] * 60,
        })
        with patch(
            "datasus_mcp.tools.diseases._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_diseases",
                {"state": "SP", "year": 2022, "disease": "DENG"},
            )
            assert "notifications" in text.lower() or "Dengue" in text
            assert "Confirmado" in text
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "query_diseases",
            {"state": "XX", "year": 2022, "disease": "DENG"},
        )
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_invalid_disease_returns_error(self):
        text = await call_tool_text(
            "query_diseases",
            {"state": "SP", "year": 2022, "disease": "INVALID"},
        )
        assert "Unknown disease" in text

    @pytest.mark.asyncio
    async def test_sex_filter(self):
        mock_df = pd.DataFrame({
            "CLASSI_FIN": [1] * 40 + [2] * 20,
            "EVOLUCAO": [1] * 60,
            "CS_SEXO": ["M"] * 30 + ["F"] * 30,
            "ID_AGRAVO": ["A90"] * 60,
        })
        with patch(
            "datasus_mcp.tools.diseases._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_diseases",
                {
                    "state": "SP",
                    "year": 2022,
                    "disease": "DENG",
                    "sex": "M",
                },
            )
            assert "30" in text


class TestQueryVaccinationsTool:
    @pytest.mark.asyncio
    async def test_returns_markdown_table(self):
        mock_df = pd.DataFrame({
            "IMUNO": ["COVID19"] * 40 + ["BCG"] * 20,
            "CS_SEXO": ["M", "F"] * 30,
            "NU_IDADE": [30] * 60,
        })
        with patch(
            "datasus_mcp.tools.vaccinations._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_vaccinations",
                {"state": "SP", "year": 2022},
            )
            assert "COVID19" in text
            assert "BCG" in text
            assert "|" in text

    @pytest.mark.asyncio
    async def test_invalid_state_returns_error(self):
        text = await call_tool_text(
            "query_vaccinations",
            {"state": "XX", "year": 2022},
        )
        assert "Unknown state" in text

    @pytest.mark.asyncio
    async def test_vaccine_filter(self):
        mock_df = pd.DataFrame({
            "IMUNO": ["COVID19"] * 40 + ["BCG"] * 20,
            "CS_SEXO": ["M", "F"] * 30,
        })
        with patch(
            "datasus_mcp.tools.vaccinations._client.download_data",
            return_value=mock_df,
        ):
            text = await call_tool_text(
                "query_vaccinations",
                {"state": "SP", "year": 2022, "vaccine": "BCG"},
            )
            assert "20" in text


class TestCompareIndicatorsTool:
    @pytest.mark.asyncio
    async def test_mortality_comparison(self):
        df_sp = pd.DataFrame({
            "CAUSABAS": ["I219"] * 100,
            "SEXO": [1, 2] * 50,
        })
        df_rj = pd.DataFrame({
            "CAUSABAS": ["I219"] * 60,
            "SEXO": [1, 2] * 30,
        })
        with patch(
            "datasus_mcp.tools.comparisons._client.download_data",
            side_effect=[df_sp, df_rj],
        ):
            text = await call_tool_text(
                "compare_indicators",
                {
                    "indicator": "mortality",
                    "states": ["SP", "RJ"],
                    "year": 2022,
                },
            )
            assert "SP" in text
            assert "RJ" in text
            assert "100" in text
            assert "60" in text

    @pytest.mark.asyncio
    async def test_invalid_indicator_returns_error(self):
        text = await call_tool_text(
            "compare_indicators",
            {
                "indicator": "invalid",
                "states": ["SP", "RJ"],
                "year": 2022,
            },
        )
        assert "Unknown indicator" in text

    @pytest.mark.asyncio
    async def test_single_state_returns_error(self):
        text = await call_tool_text(
            "compare_indicators",
            {
                "indicator": "mortality",
                "states": ["SP"],
                "year": 2022,
            },
        )
        assert "at least 2" in text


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
