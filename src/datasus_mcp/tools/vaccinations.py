"""MCP tool for querying SI-PNI (vaccination) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import aggregate_vaccinations
from datasus_mcp.domain.formatters import format_vaccinations_result
from datasus_mcp.domain.models import VaccinationQuery, validate_state, validate_year
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def query_vaccinations(
    state: str,
    year: int,
    vaccine: str | None = None,
    sex: str | None = None,
    limit: int = 20,
) -> str:
    """Query vaccination records from SI-PNI.

    Returns vaccination counts by immunobiological type.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        vaccine: Optional vaccine/immunobiological name to filter
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "SI-PNI")
    except ValueError as e:
        return str(e)

    query = VaccinationQuery(
        state=state,
        year=year,
        vaccine=vaccine,
        sex=sex,
        limit=limit,
    )

    try:
        df = _client.download_data("SI-PNI", state, year)
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_vaccinations(df, query)
    return format_vaccinations_result(result)
