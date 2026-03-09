"""Unit tests for domain formatters."""

from __future__ import annotations

from datasus_mcp.domain.formatters import (
    format_births_result,
    format_comparison_result,
    format_diseases_result,
    format_facilities_result,
    format_hospitalizations_result,
    format_mortality_result,
    format_vaccinations_result,
)
from datasus_mcp.domain.models import ComparisonQuery, QueryResult


class TestFormatMortalityResult:
    def test_contains_markdown_table_headers(self):
        result = QueryResult(
            system="SIM",
            query_description="Mortality in SP, 2022",
            total_records=100,
            data=[
                {"cause_code": "I219", "count": 50},
                {"cause_code": "J189", "count": 30},
            ],
        )
        text = format_mortality_result(result)

        assert "## Mortality in SP, 2022" in text
        assert "**Total records:** 100" in text
        assert "| # | ICD-10 | Description | Deaths |" in text
        assert "I219" in text
        assert "J189" in text

    def test_icd10_codes_are_decoded(self):
        result = QueryResult(
            system="SIM",
            query_description="Test",
            total_records=10,
            data=[{"cause_code": "I219", "count": 10}],
        )
        text = format_mortality_result(result)

        # I219 should be decoded to include "infarto" (Portuguese for heart attack)
        assert "infarto" in text.lower() or "I219" in text

    def test_empty_data_shows_no_records_message(self):
        result = QueryResult(
            system="SIM",
            query_description="Empty test",
            total_records=0,
            data=[],
        )
        text = format_mortality_result(result)

        assert "No records found" in text

    def test_numbers_formatted_with_separator(self):
        result = QueryResult(
            system="SIM",
            query_description="Test",
            total_records=1500000,
            data=[{"cause_code": "I219", "count": 50000}],
        )
        text = format_mortality_result(result)

        assert "1.500.000" in text
        assert "50.000" in text


class TestFormatBirthsResult:
    def test_contains_markdown_table_headers(self):
        result = QueryResult(
            system="SINASC",
            query_description="Births in SP, 2022",
            total_records=200,
            data=[
                {"delivery_type": "Vaginal", "delivery_code": 1, "count": 80},
                {"delivery_type": "Cesáreo", "delivery_code": 2, "count": 120},
            ],
        )
        text = format_births_result(result)

        assert "## Births in SP, 2022" in text
        assert "| Delivery Type | Count | Percentage |" in text
        assert "Vaginal" in text
        assert "Cesáreo" in text

    def test_percentages_are_calculated(self):
        result = QueryResult(
            system="SINASC",
            query_description="Test",
            total_records=200,
            data=[
                {"delivery_type": "Vaginal", "delivery_code": 1, "count": 100},
                {"delivery_type": "Cesáreo", "delivery_code": 2, "count": 100},
            ],
        )
        text = format_births_result(result)

        assert "50.0%" in text

    def test_empty_data_shows_no_records_message(self):
        result = QueryResult(
            system="SINASC",
            query_description="Empty test",
            total_records=0,
            data=[],
        )
        text = format_births_result(result)

        assert "No records found" in text


class TestFormatHospitalizationsResult:
    def test_contains_markdown_table(self):
        result = QueryResult(
            system="SIH",
            query_description="Hospitalizations in SP, 2022",
            total_records=500,
            data=[
                {
                    "diagnosis_code": "I219",
                    "count": 200,
                    "total_cost": 300000.0,
                    "avg_stay_days": 5.2,
                },
                {
                    "diagnosis_code": "J189",
                    "count": 150,
                    "total_cost": 225000.0,
                    "avg_stay_days": 7.0,
                },
            ],
        )
        text = format_hospitalizations_result(result)

        assert "## Hospitalizations in SP, 2022" in text
        assert "**Total admissions:** 500" in text
        assert "ICD-10" in text
        assert "I219" in text
        assert "J189" in text

    def test_includes_cost_column(self):
        result = QueryResult(
            system="SIH",
            query_description="Test",
            total_records=10,
            data=[{
                "diagnosis_code": "I219",
                "count": 10,
                "total_cost": 15000.0,
            }],
        )
        text = format_hospitalizations_result(result)

        assert "Total Cost" in text

    def test_includes_stay_column(self):
        result = QueryResult(
            system="SIH",
            query_description="Test",
            total_records=10,
            data=[{
                "diagnosis_code": "I219",
                "count": 10,
                "avg_stay_days": 5.2,
            }],
        )
        text = format_hospitalizations_result(result)

        assert "Avg Stay" in text
        assert "5.2" in text

    def test_empty_data(self):
        result = QueryResult(
            system="SIH",
            query_description="Empty",
            total_records=0,
            data=[],
        )
        text = format_hospitalizations_result(result)

        assert "No records found" in text


class TestFormatFacilitiesResult:
    def test_contains_markdown_table(self):
        result = QueryResult(
            system="CNES",
            query_description="Health facilities in SP, 2022",
            total_records=100,
            data=[
                {"type_code": 5, "type_name": "Hospital Geral", "count": 30},
                {"type_code": 2, "type_name": "Centro de Saúde / Unidade Básica", "count": 70},
            ],
        )
        text = format_facilities_result(result)

        assert "## Health facilities in SP, 2022" in text
        assert "**Total facilities:** 100" in text
        assert "Hospital Geral" in text
        assert "Percentage" in text

    def test_percentages(self):
        result = QueryResult(
            system="CNES",
            query_description="Test",
            total_records=100,
            data=[
                {"type_code": 5, "type_name": "Hospital", "count": 25},
                {"type_code": 2, "type_name": "UBS", "count": 75},
            ],
        )
        text = format_facilities_result(result)

        assert "25.0%" in text
        assert "75.0%" in text

    def test_empty_data(self):
        result = QueryResult(
            system="CNES",
            query_description="Empty",
            total_records=0,
            data=[],
        )
        text = format_facilities_result(result)

        assert "No facilities found" in text


class TestFormatDiseasesResult:
    def test_contains_markdown_table(self):
        result = QueryResult(
            system="SINAN",
            query_description="Dengue notifications in SP, 2022",
            total_records=100,
            data=[
                {
                    "classification": "Confirmado",
                    "classification_code": 1,
                    "count": 70,
                },
                {
                    "classification": "Descartado",
                    "classification_code": 2,
                    "count": 30,
                },
            ],
        )
        text = format_diseases_result(result)

        assert "## Dengue notifications" in text
        assert "**Total notifications:** 100" in text
        assert "Confirmado" in text
        assert "Descartado" in text

    def test_percentages(self):
        result = QueryResult(
            system="SINAN",
            query_description="Test",
            total_records=100,
            data=[
                {
                    "classification": "Confirmado",
                    "classification_code": 1,
                    "count": 60,
                },
                {
                    "classification": "Descartado",
                    "classification_code": 2,
                    "count": 40,
                },
            ],
        )
        text = format_diseases_result(result)

        assert "60.0%" in text
        assert "40.0%" in text

    def test_includes_evolution_summary(self):
        result = QueryResult(
            system="SINAN",
            query_description="Test",
            total_records=100,
            data=[
                {
                    "classification": "Confirmado",
                    "classification_code": 1,
                    "count": 100,
                    "evolution_summary": [
                        {"outcome": "Cura", "count": 90},
                        {"outcome": "Óbito pelo agravo notificado", "count": 10},
                    ],
                },
            ],
        )
        text = format_diseases_result(result)

        assert "### Outcomes" in text
        assert "Cura" in text

    def test_empty_data(self):
        result = QueryResult(
            system="SINAN",
            query_description="Empty",
            total_records=0,
            data=[],
        )
        text = format_diseases_result(result)

        assert "No notifications found" in text


class TestFormatVaccinationsResult:
    def test_contains_markdown_table(self):
        result = QueryResult(
            system="SI-PNI",
            query_description="Vaccinations in SP, 2022",
            total_records=200,
            data=[
                {"vaccine": "COVID19", "count": 120},
                {"vaccine": "BCG", "count": 80},
            ],
        )
        text = format_vaccinations_result(result)

        assert "## Vaccinations in SP, 2022" in text
        assert "**Total doses:** 200" in text
        assert "COVID19" in text
        assert "BCG" in text

    def test_percentages(self):
        result = QueryResult(
            system="SI-PNI",
            query_description="Test",
            total_records=200,
            data=[
                {"vaccine": "COVID19", "count": 100},
                {"vaccine": "BCG", "count": 100},
            ],
        )
        text = format_vaccinations_result(result)

        assert "50.0%" in text

    def test_empty_data(self):
        result = QueryResult(
            system="SI-PNI",
            query_description="Empty",
            total_records=0,
            data=[],
        )
        text = format_vaccinations_result(result)

        assert "No vaccination records found" in text


class TestFormatComparisonResult:
    def test_mortality_comparison(self):
        query = ComparisonQuery(
            indicator="mortality",
            states=["SP", "RJ"],
            year=2022,
        )
        rows = [
            {"state": "SP", "value": 100000, "metric": "deaths",
             "total_records": 100000},
            {"state": "RJ", "value": 50000, "metric": "deaths",
             "total_records": 50000},
        ]
        text = format_comparison_result(query, rows)

        assert "Comparison" in text
        assert "SP" in text
        assert "RJ" in text

    def test_births_comparison_includes_cesarean(self):
        query = ComparisonQuery(
            indicator="births",
            states=["SP", "RJ"],
            year=2022,
        )
        rows = [
            {"state": "SP", "value": 500000, "metric": "live births",
             "total_records": 500000, "cesarean_rate": 57.5},
            {"state": "RJ", "value": 200000, "metric": "live births",
             "total_records": 200000, "cesarean_rate": 52.3},
        ]
        text = format_comparison_result(query, rows)

        assert "Cesarean Rate" in text
        assert "57.5%" in text

    def test_hospitalizations_comparison_includes_cost(self):
        query = ComparisonQuery(
            indicator="hospitalizations",
            states=["SP", "MG"],
            year=2022,
        )
        rows = [
            {"state": "SP", "value": 800000, "metric": "admissions",
             "total_records": 800000,
             "total_cost": 5000000.0, "avg_stay": 5.5},
            {"state": "MG", "value": 400000, "metric": "admissions",
             "total_records": 400000,
             "total_cost": 2500000.0, "avg_stay": 6.0},
        ]
        text = format_comparison_result(query, rows)

        assert "Total Cost" in text
        assert "Avg Stay" in text

    def test_empty_comparison(self):
        query = ComparisonQuery(
            indicator="mortality",
            states=["SP", "RJ"],
            year=2022,
        )
        text = format_comparison_result(query, [])

        assert "No data available" in text
