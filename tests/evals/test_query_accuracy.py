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


class TestHospitalizationQueryAccuracy:
    @pytest.fixture
    def realistic_hosp_df(self) -> pd.DataFrame:
        causes = (
            ["I219"] * 80
            + ["J189"] * 60
            + ["S720"] * 40
            + ["O800"] * 30
            + ["K359"] * 20
        )
        return pd.DataFrame({
            "DIAG_PRINC": causes,
            "SEXO": ([1, 2] * 115)[:230],
            "DIAS_PERM": [5] * 80 + [7] * 60 + [12] * 40 + [3] * 30 + [4] * 20,
            "VAL_TOT": (
                [1500.0] * 80 + [2000.0] * 60
                + [8000.0] * 40 + [1000.0] * 30 + [1200.0] * 20
            ),
            "MUNIC_RES": ["3550308"] * 230,
        })

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_top_diagnosis_is_cardiac(self, realistic_hosp_df):
        with patch(
            "datasus_mcp.tools.hospitalizations._client.download_data",
            return_value=realistic_hosp_df,
        ):
            text = await call_tool_text(
                "query_hospitalizations", {"state": "SP", "year": 2022}
            )
            data_lines = [line for line in text.split("\n") if "| 1 |" in line]
            assert len(data_lines) > 0
            assert "I219" in data_lines[0]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_includes_cost_and_stay(self, realistic_hosp_df):
        with patch(
            "datasus_mcp.tools.hospitalizations._client.download_data",
            return_value=realistic_hosp_df,
        ):
            text = await call_tool_text(
                "query_hospitalizations", {"state": "SP", "year": 2022}
            )
            assert "Total Cost" in text
            assert "Avg Stay" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_accurate(self, realistic_hosp_df):
        with patch(
            "datasus_mcp.tools.hospitalizations._client.download_data",
            return_value=realistic_hosp_df,
        ):
            text = await call_tool_text(
                "query_hospitalizations", {"state": "SP", "year": 2022}
            )
            assert "230" in text


class TestFacilityQueryAccuracy:
    @pytest.fixture
    def realistic_facility_df(self) -> pd.DataFrame:
        return pd.DataFrame({
            "TP_UNID": [2] * 500 + [5] * 50 + [36] * 100 + [73] * 30,
            "FANTASIA": (
                ["UBS CENTRAL"] * 500
                + ["HOSPITAL GERAL"] * 50
                + ["CLINICA SAUDE"] * 100
                + ["UPA 24H"] * 30
            ),
            "CODUFMUN": ["3550308"] * 680,
        })

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_primary_care_most_common(self, realistic_facility_df):
        with patch(
            "datasus_mcp.tools.facilities._client.download_data",
            return_value=realistic_facility_df,
        ):
            text = await call_tool_text(
                "search_facilities", {"state": "SP", "year": 2022}
            )
            data_lines = [line for line in text.split("\n") if "| 1 |" in line]
            assert len(data_lines) > 0
            assert "Centro de Saúde" in data_lines[0] or "Unidade Básica" in data_lines[0]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_accurate(self, realistic_facility_df):
        with patch(
            "datasus_mcp.tools.facilities._client.download_data",
            return_value=realistic_facility_df,
        ):
            text = await call_tool_text(
                "search_facilities", {"state": "SP", "year": 2022}
            )
            assert "680" in text


class TestDiseaseQueryAccuracy:
    @pytest.fixture
    def realistic_disease_df(self) -> pd.DataFrame:
        return pd.DataFrame({
            "CLASSI_FIN": [1] * 300 + [2] * 100 + [5] * 50,
            "EVOLUCAO": [1] * 400 + [2] * 20 + [9] * 30,
            "CS_SEXO": (["M", "F"] * 225)[:450],
            "ID_AGRAVO": ["A90"] * 450,
            "ID_MUNICIP": ["3550308"] * 450,
        })

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_confirmed_is_majority(self, realistic_disease_df):
        with patch(
            "datasus_mcp.tools.diseases._client.download_data",
            return_value=realistic_disease_df,
        ):
            text = await call_tool_text(
                "query_diseases",
                {"state": "SP", "year": 2022, "disease": "DENG"},
            )
            data_lines = [
                line for line in text.split("\n") if "| 1 |" in line
            ]
            assert len(data_lines) > 0
            assert "Confirmado" in data_lines[0]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_includes_outcomes(self, realistic_disease_df):
        with patch(
            "datasus_mcp.tools.diseases._client.download_data",
            return_value=realistic_disease_df,
        ):
            text = await call_tool_text(
                "query_diseases",
                {"state": "SP", "year": 2022, "disease": "DENG"},
            )
            assert "Outcomes" in text or "Cura" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_accurate(self, realistic_disease_df):
        with patch(
            "datasus_mcp.tools.diseases._client.download_data",
            return_value=realistic_disease_df,
        ):
            text = await call_tool_text(
                "query_diseases",
                {"state": "SP", "year": 2022, "disease": "DENG"},
            )
            assert "450" in text


class TestVaccinationQueryAccuracy:
    @pytest.fixture
    def realistic_vacc_df(self) -> pd.DataFrame:
        return pd.DataFrame({
            "IMUNO": (
                ["COVID19"] * 200
                + ["BCG"] * 100
                + ["HEPATITEB"] * 80
                + ["POLIO"] * 60
                + ["DTP"] * 40
            ),
            "CS_SEXO": (["M", "F"] * 240)[:480],
            "NU_IDADE": [30] * 480,
        })

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_top_vaccine_is_covid(self, realistic_vacc_df):
        with patch(
            "datasus_mcp.tools.vaccinations._client.download_data",
            return_value=realistic_vacc_df,
        ):
            text = await call_tool_text(
                "query_vaccinations",
                {"state": "SP", "year": 2022},
            )
            data_lines = [
                line for line in text.split("\n") if "| 1 |" in line
            ]
            assert len(data_lines) > 0
            assert "COVID19" in data_lines[0]

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_total_count_accurate(self, realistic_vacc_df):
        with patch(
            "datasus_mcp.tools.vaccinations._client.download_data",
            return_value=realistic_vacc_df,
        ):
            text = await call_tool_text(
                "query_vaccinations",
                {"state": "SP", "year": 2022},
            )
            assert "480" in text


class TestComparisonAccuracy:
    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_comparison_shows_both_states(self):
        df_sp = pd.DataFrame({
            "CAUSABAS": ["I219"] * 200,
            "SEXO": [1, 2] * 100,
        })
        df_rj = pd.DataFrame({
            "CAUSABAS": ["I219"] * 120,
            "SEXO": [1, 2] * 60,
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
            assert "200" in text
            assert "120" in text

    @pytest.mark.asyncio
    @pytest.mark.eval
    async def test_births_comparison_has_cesarean_rate(self):
        df_sp = pd.DataFrame({
            "PARTO": [2] * 570 + [1] * 430,
            "SEXO": ([1, 2] * 500)[:1000],
        })
        df_rj = pd.DataFrame({
            "PARTO": [2] * 520 + [1] * 480,
            "SEXO": ([1, 2] * 500)[:1000],
        })
        with patch(
            "datasus_mcp.tools.comparisons._client.download_data",
            side_effect=[df_sp, df_rj],
        ):
            text = await call_tool_text(
                "compare_indicators",
                {
                    "indicator": "births",
                    "states": ["SP", "RJ"],
                    "year": 2022,
                },
            )
            assert "Cesarean" in text
            assert "57.0%" in text
            assert "52.0%" in text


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
