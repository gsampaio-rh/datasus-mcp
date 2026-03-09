"""MCP tool for querying SINASC (births) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import aggregate_births
from datasus_mcp.domain.formatters import format_births_result
from datasus_mcp.domain.models import BirthsQuery, validate_state, validate_year
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def query_births(
    state: str,
    year: int,
    delivery_type: str | None = None,
    sex: str | None = None,
    limit: int = 20,
) -> str:
    """Query birth records from SINASC (Live Births Information System).

    Returns birth statistics by delivery type with counts.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        delivery_type: Optional filter — "vaginal" or "cesarean"
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "SINASC")
    except ValueError as e:
        return str(e)

    query = BirthsQuery(
        state=state,
        year=year,
        delivery_type=delivery_type,
        sex=sex,
        limit=limit,
    )

    try:
        df = _client.download_data("SINASC", state, year)
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_births(df, query)
    return format_births_result(result)
