"""Unit tests for domain aggregation functions."""

from __future__ import annotations

import pandas as pd
import pytest

from datasus_mcp.domain.aggregations import (
    aggregate_births,
    aggregate_mortality,
    decode_delivery_type,
    decode_sex,
)
from datasus_mcp.domain.models import BirthsQuery, MortalityQuery


@pytest.fixture
def mortality_df() -> pd.DataFrame:
    """Fixture DataFrame simulating SIM mortality data."""
    return pd.DataFrame({
        "CAUSABAS": ["I219", "I219", "I219", "J189", "J189", "A90", "X99"],
        "SEXO": [1, 2, 1, 1, 2, 1, 2],
        "IDADE": [460, 470, 455, 380, 465, 425, 430],
    })


@pytest.fixture
def births_df() -> pd.DataFrame:
    """Fixture DataFrame simulating SINASC births data."""
    return pd.DataFrame({
        "PARTO": [1, 2, 2, 1, 2, 2, 1, 1, 2],
        "SEXO": [1, 2, 1, 2, 1, 2, 1, 2, 1],
        "PESO": [3200, 2800, 3500, 3000, 3100, 2900, 3400, 3300, 3600],
    })


@pytest.fixture
def empty_df() -> pd.DataFrame:
    return pd.DataFrame()


class TestDecodeSex:
    def test_male(self):
        assert decode_sex(1) == "Masculino"

    def test_female(self):
        assert decode_sex(2) == "Feminino"

    def test_unknown(self):
        assert decode_sex(0) == "Ignorado"
        assert decode_sex(9) == "Ignorado"

    def test_string_code(self):
        assert decode_sex("1") == "Masculino"

    def test_float_code(self):
        assert decode_sex(1.0) == "Masculino"


class TestDecodeDeliveryType:
    def test_vaginal(self):
        assert decode_delivery_type(1) == "Vaginal"

    def test_cesarean(self):
        assert decode_delivery_type(2) == "Cesáreo"

    def test_unknown(self):
        assert decode_delivery_type(9) == "Ignorado"


class TestAggregateMortality:
    def test_groups_by_cause_and_sorts_desc(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022)
        result = aggregate_mortality(mortality_df, query)

        assert result.system == "SIM"
        assert result.total_records == 7
        assert len(result.data) > 0
        assert result.data[0]["cause_code"] == "I219"
        assert result.data[0]["count"] == 3

    def test_filter_by_sex_male(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022, sex="M")
        result = aggregate_mortality(mortality_df, query)

        assert result.total_records == 4

    def test_filter_by_sex_female(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022, sex="F")
        result = aggregate_mortality(mortality_df, query)

        assert result.total_records == 3

    def test_filter_by_icd10_prefix(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022, cause_icd10="I21")
        result = aggregate_mortality(mortality_df, query)

        assert result.total_records == 3
        assert all(r["cause_code"].startswith("I21") for r in result.data)

    def test_limit_caps_output(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022, limit=2)
        result = aggregate_mortality(mortality_df, query)

        assert len(result.data) <= 2

    def test_empty_dataframe(self, empty_df):
        query = MortalityQuery(state="SP", year=2022)
        result = aggregate_mortality(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_query_description_includes_state_and_year(self, mortality_df):
        query = MortalityQuery(state="SP", year=2022)
        result = aggregate_mortality(mortality_df, query)

        assert "SP" in result.query_description
        assert "2022" in result.query_description


class TestAggregateBirths:
    def test_groups_by_delivery_type(self, births_df):
        query = BirthsQuery(state="SP", year=2022)
        result = aggregate_births(births_df, query)

        assert result.system == "SINASC"
        assert result.total_records == 9
        assert len(result.data) == 2

    def test_filter_by_sex(self, births_df):
        query = BirthsQuery(state="SP", year=2022, sex="M")
        result = aggregate_births(births_df, query)

        assert result.total_records == 5

    def test_filter_by_delivery_type_vaginal(self, births_df):
        query = BirthsQuery(state="SP", year=2022, delivery_type="vaginal")
        result = aggregate_births(births_df, query)

        # Only vaginal deliveries (PARTO=1) = 4 records
        assert result.total_records == 4

    def test_filter_by_delivery_type_cesarean(self, births_df):
        query = BirthsQuery(state="SP", year=2022, delivery_type="cesarean")
        result = aggregate_births(births_df, query)

        # Only cesarean deliveries (PARTO=2) = 5 records
        assert result.total_records == 5

    def test_empty_dataframe(self, empty_df):
        query = BirthsQuery(state="SP", year=2022)
        result = aggregate_births(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_limit_caps_output(self, births_df):
        query = BirthsQuery(state="SP", year=2022, limit=1)
        result = aggregate_births(births_df, query)

        assert len(result.data) <= 1
