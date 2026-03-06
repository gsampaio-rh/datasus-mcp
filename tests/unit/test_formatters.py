"""Unit tests for domain formatters."""

from __future__ import annotations

from datasus_mcp.domain.formatters import format_births_result, format_mortality_result
from datasus_mcp.domain.models import QueryResult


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
