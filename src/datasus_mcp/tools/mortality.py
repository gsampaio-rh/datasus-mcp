"""MCP tool for querying SIM (mortality) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import aggregate_mortality
from datasus_mcp.domain.formatters import format_mortality_result
from datasus_mcp.domain.models import MortalityQuery, validate_state, validate_year
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def query_mortality(
    state: str,
    year: int,
    cause_icd10: str | None = None,
    sex: str | None = None,
    limit: int = 20,
) -> str:
    """Query death records from SIM (Mortality Information System).

    Returns the top causes of death with counts and ICD-10 descriptions.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        cause_icd10: Optional ICD-10 prefix to filter by (e.g. "I21" for heart attacks)
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "SIM")
    except ValueError as e:
        return str(e)

    query = MortalityQuery(
        state=state,
        year=year,
        cause_icd10=cause_icd10,
        sex=sex,
        limit=limit,
    )

    try:
        df = _client.download_data("SIM", state, year)
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_mortality(df, query)
    return format_mortality_result(result)
