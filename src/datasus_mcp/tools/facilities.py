"""MCP tool for searching CNES (health facility) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import aggregate_facilities
from datasus_mcp.domain.formatters import format_facilities_result
from datasus_mcp.domain.models import FacilityQuery, validate_state, validate_year
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def search_facilities(
    state: str,
    year: int,
    facility_type: str | None = None,
    search_term: str | None = None,
    limit: int = 20,
) -> str:
    """Search health facilities from CNES.

    Returns facility counts by type for a state and year.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        facility_type: Optional type filter (e.g. "Hospital", "UBS")
        search_term: Optional name search (partial match)
        limit: Max number of result categories (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "CNES")
    except ValueError as e:
        return str(e)

    query = FacilityQuery(
        state=state,
        year=year,
        facility_type=facility_type,
        search_term=search_term,
        limit=limit,
    )

    try:
        df = _client.download_data("CNES", state, year)
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_facilities(df, query)
    return format_facilities_result(result)
