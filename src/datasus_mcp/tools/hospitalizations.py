"""MCP tool for querying SIH (hospital admissions) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import aggregate_hospitalizations
from datasus_mcp.domain.formatters import format_hospitalizations_result
from datasus_mcp.domain.models import (
    HospitalizationQuery,
    validate_state,
    validate_year,
)
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def query_hospitalizations(
    state: str,
    year: int,
    diagnosis_icd10: str | None = None,
    sex: str | None = None,
    limit: int = 20,
) -> str:
    """Query hospital admission records from SIH.

    Returns top diagnoses with admission counts, average stay, and costs.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        diagnosis_icd10: Optional ICD-10 prefix to filter (e.g. "I21")
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "SIH")
    except ValueError as e:
        return str(e)

    query = HospitalizationQuery(
        state=state,
        year=year,
        diagnosis_icd10=diagnosis_icd10,
        sex=sex,
        limit=limit,
    )

    try:
        df = _client.download_data("SIH", state, year)
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_hospitalizations(df, query)
    return format_hospitalizations_result(result)
