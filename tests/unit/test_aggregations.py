"""Unit tests for domain aggregation functions."""

from __future__ import annotations

import pandas as pd
import pytest

from datasus_mcp.domain.aggregations import (
    aggregate_births,
    aggregate_diseases,
    aggregate_facilities,
    aggregate_hospitalizations,
    aggregate_mortality,
    aggregate_vaccinations,
    build_comparison_row,
    decode_classification,
    decode_delivery_type,
    decode_evolution,
    decode_facility_type,
    decode_sex,
)
from datasus_mcp.domain.models import (
    BirthsQuery,
    DiseaseQuery,
    FacilityQuery,
    HospitalizationQuery,
    MortalityQuery,
    VaccinationQuery,
)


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


# -- SIH Aggregation Tests ---------------------------------------------------


@pytest.fixture
def hospitalizations_df() -> pd.DataFrame:
    """Fixture DataFrame simulating SIH hospital admissions data."""
    return pd.DataFrame({
        "DIAG_PRINC": ["I219"] * 30 + ["J189"] * 20 + ["S720"] * 10,
        "SEXO": [1, 2] * 30,
        "DIAS_PERM": [5] * 30 + [7] * 20 + [10] * 10,
        "VAL_TOT": [1500.0] * 30 + [2000.0] * 20 + [5000.0] * 10,
        "MUNIC_RES": ["3550308"] * 60,
    })


@pytest.fixture
def facilities_df() -> pd.DataFrame:
    """Fixture DataFrame simulating CNES facility data."""
    return pd.DataFrame({
        "TP_UNID": [5] * 20 + [2] * 40 + [36] * 15 + [73] * 10,
        "FANTASIA": [
            "HOSP GERAL SAO PAULO"
        ] * 20 + [
            "UBS CENTRAL"
        ] * 40 + [
            "CLINICA SAUDE"
        ] * 15 + [
            "UPA 24H"
        ] * 10,
        "CODUFMUN": ["3550308"] * 85,
        "VINC_SUS": [1] * 85,
    })


class TestDecodeFacilityType:
    def test_hospital_geral(self):
        assert decode_facility_type(5) == "Hospital Geral"

    def test_centro_de_saude(self):
        assert decode_facility_type(2) == "Centro de Saúde / Unidade Básica"

    def test_unknown_code(self):
        assert "Tipo" in decode_facility_type(999)

    def test_string_code(self):
        assert decode_facility_type("5") == "Hospital Geral"


class TestAggregateHospitalizations:
    def test_groups_by_diagnosis(self, hospitalizations_df):
        query = HospitalizationQuery(state="SP", year=2022)
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert result.system == "SIH"
        assert result.total_records == 60
        assert len(result.data) > 0
        assert result.data[0]["diagnosis_code"] == "I219"
        assert result.data[0]["count"] == 30

    def test_includes_cost_data(self, hospitalizations_df):
        query = HospitalizationQuery(state="SP", year=2022)
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert "total_cost" in result.data[0]
        assert result.data[0]["total_cost"] > 0

    def test_includes_avg_stay(self, hospitalizations_df):
        query = HospitalizationQuery(state="SP", year=2022)
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert "avg_stay_days" in result.data[0]
        assert result.data[0]["avg_stay_days"] == 5.0

    def test_filter_by_sex(self, hospitalizations_df):
        query = HospitalizationQuery(state="SP", year=2022, sex="M")
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert result.total_records == 30

    def test_filter_by_icd10_prefix(self, hospitalizations_df):
        query = HospitalizationQuery(
            state="SP", year=2022, diagnosis_icd10="I21"
        )
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert result.total_records == 30
        assert all(
            r["diagnosis_code"].startswith("I21") for r in result.data
        )

    def test_empty_dataframe(self, empty_df):
        query = HospitalizationQuery(state="SP", year=2022)
        result = aggregate_hospitalizations(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_limit_caps_output(self, hospitalizations_df):
        query = HospitalizationQuery(state="SP", year=2022, limit=1)
        result = aggregate_hospitalizations(hospitalizations_df, query)

        assert len(result.data) <= 1


class TestAggregateFacilities:
    def test_groups_by_type(self, facilities_df):
        query = FacilityQuery(state="SP", year=2022)
        result = aggregate_facilities(facilities_df, query)

        assert result.system == "CNES"
        assert result.total_records == 85
        assert len(result.data) == 4

    def test_filter_by_facility_type(self, facilities_df):
        query = FacilityQuery(
            state="SP", year=2022, facility_type="Hospital"
        )
        result = aggregate_facilities(facilities_df, query)

        assert result.total_records == 20

    def test_search_by_name(self, facilities_df):
        query = FacilityQuery(
            state="SP", year=2022, search_term="UBS"
        )
        result = aggregate_facilities(facilities_df, query)

        assert result.total_records == 40

    def test_empty_dataframe(self, empty_df):
        query = FacilityQuery(state="SP", year=2022)
        result = aggregate_facilities(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_limit_caps_output(self, facilities_df):
        query = FacilityQuery(state="SP", year=2022, limit=2)
        result = aggregate_facilities(facilities_df, query)

        assert len(result.data) <= 2


# -- SINAN (Diseases) Tests --------------------------------------------------


class TestDecodeClassification:
    def test_confirmed(self):
        assert decode_classification(1) == "Confirmado"

    def test_discarded(self):
        assert decode_classification(2) == "Descartado"

    def test_unknown_code(self):
        assert "Código" in decode_classification(99)

    def test_string_code(self):
        assert decode_classification("1") == "Confirmado"


class TestDecodeEvolution:
    def test_cure(self):
        assert decode_evolution(1) == "Cura"

    def test_death(self):
        assert decode_evolution(2) == "Óbito pelo agravo notificado"

    def test_unknown(self):
        assert decode_evolution(9) == "Ignorado"


@pytest.fixture
def diseases_df() -> pd.DataFrame:
    """Fixture DataFrame simulating SINAN dengue data."""
    return pd.DataFrame({
        "CLASSI_FIN": [1] * 50 + [2] * 20 + [5] * 10,
        "EVOLUCAO": [1] * 60 + [2] * 5 + [9] * 15,
        "CS_SEXO": ["M"] * 40 + ["F"] * 40,
        "ID_AGRAVO": ["A90"] * 80,
        "ID_MUNICIP": ["3550308"] * 80,
    })


class TestAggregateDiseases:
    def test_groups_by_classification(self, diseases_df):
        query = DiseaseQuery(state="SP", year=2022, disease="DENG")
        result = aggregate_diseases(diseases_df, query)

        assert result.system == "SINAN"
        assert result.total_records == 80
        assert len(result.data) > 0
        assert result.data[0]["classification"] == "Confirmado"
        assert result.data[0]["count"] == 50

    def test_includes_evolution_summary(self, diseases_df):
        query = DiseaseQuery(state="SP", year=2022, disease="DENG")
        result = aggregate_diseases(diseases_df, query)

        assert "evolution_summary" in result.data[0]
        summary = result.data[0]["evolution_summary"]
        assert len(summary) > 0
        outcomes = [s["outcome"] for s in summary]
        assert "Cura" in outcomes

    def test_filter_by_sex(self, diseases_df):
        query = DiseaseQuery(
            state="SP", year=2022, disease="DENG", sex="M"
        )
        result = aggregate_diseases(diseases_df, query)

        assert result.total_records == 40

    def test_filter_by_classification(self, diseases_df):
        query = DiseaseQuery(
            state="SP", year=2022, disease="DENG", classification="1"
        )
        result = aggregate_diseases(diseases_df, query)

        assert result.total_records == 50

    def test_empty_dataframe(self, empty_df):
        query = DiseaseQuery(state="SP", year=2022, disease="DENG")
        result = aggregate_diseases(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_description_includes_disease_name(self, diseases_df):
        query = DiseaseQuery(state="SP", year=2022, disease="DENG")
        result = aggregate_diseases(diseases_df, query)

        assert "Dengue" in result.query_description
        assert "SP" in result.query_description

    def test_limit_caps_output(self, diseases_df):
        query = DiseaseQuery(
            state="SP", year=2022, disease="DENG", limit=1
        )
        result = aggregate_diseases(diseases_df, query)

        assert len(result.data) <= 1


# -- SI-PNI (Vaccinations) Tests ---------------------------------------------


@pytest.fixture
def vaccinations_df() -> pd.DataFrame:
    """Fixture DataFrame simulating SI-PNI vaccination data."""
    return pd.DataFrame({
        "IMUNO": (
            ["COVID19"] * 30
            + ["BCG"] * 25
            + ["HEPATITEB"] * 15
            + ["POLIO"] * 10
        ),
        "CS_SEXO": ["M", "F"] * 40,
        "NU_IDADE": [30] * 80,
        "ID_MUNICIP": ["3550308"] * 80,
    })


class TestAggregateVaccinations:
    def test_groups_by_vaccine(self, vaccinations_df):
        query = VaccinationQuery(state="SP", year=2022)
        result = aggregate_vaccinations(vaccinations_df, query)

        assert result.system == "SI-PNI"
        assert result.total_records == 80
        assert len(result.data) == 4
        assert result.data[0]["vaccine"] == "COVID19"
        assert result.data[0]["count"] == 30

    def test_filter_by_vaccine(self, vaccinations_df):
        query = VaccinationQuery(
            state="SP", year=2022, vaccine="BCG"
        )
        result = aggregate_vaccinations(vaccinations_df, query)

        assert result.total_records == 25

    def test_filter_by_sex(self, vaccinations_df):
        query = VaccinationQuery(
            state="SP", year=2022, sex="M"
        )
        result = aggregate_vaccinations(vaccinations_df, query)

        assert result.total_records == 40

    def test_empty_dataframe(self, empty_df):
        query = VaccinationQuery(state="SP", year=2022)
        result = aggregate_vaccinations(empty_df, query)

        assert result.total_records == 0
        assert result.data == []

    def test_limit_caps_output(self, vaccinations_df):
        query = VaccinationQuery(state="SP", year=2022, limit=2)
        result = aggregate_vaccinations(vaccinations_df, query)

        assert len(result.data) <= 2


# -- Comparison Tests ---------------------------------------------------------


class TestBuildComparisonRow:
    def test_mortality_row(self, mortality_df):
        row = build_comparison_row("SP", mortality_df, "mortality")

        assert row["state"] == "SP"
        assert row["value"] == 7
        assert row["metric"] == "deaths"

    def test_births_row(self, births_df):
        row = build_comparison_row("SP", births_df, "births")

        assert row["state"] == "SP"
        assert row["value"] == 9
        assert "cesarean_rate" in row

    def test_hospitalizations_row(self, hospitalizations_df):
        row = build_comparison_row(
            "SP", hospitalizations_df, "hospitalizations"
        )

        assert row["state"] == "SP"
        assert row["value"] == 60
        assert "total_cost" in row
        assert "avg_stay" in row

    def test_unknown_indicator(self, mortality_df):
        row = build_comparison_row("SP", mortality_df, "unknown")

        assert row["value"] == 7
        assert row["metric"] == "unknown"
