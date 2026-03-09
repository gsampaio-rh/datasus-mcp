"""MCP tool for querying SINAN (notifiable diseases) data."""

from __future__ import annotations

from datasus_mcp.domain.aggregations import SINAN_DISEASES, aggregate_diseases
from datasus_mcp.domain.formatters import format_diseases_result
from datasus_mcp.domain.models import DiseaseQuery, validate_state, validate_year
from datasus_mcp.infrastructure.datasus_client import DatasusClient

_client = DatasusClient()


def query_diseases(
    state: str,
    year: int,
    disease: str,
    sex: str | None = None,
    classification: str | None = None,
    limit: int = 20,
) -> str:
    """Query notifiable disease records from SINAN.

    Returns case counts by classification and outcomes.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        disease: SINAN disease code (DENG, CHIK, ZIKA, MALA, TUBE, HANS, ANIM)
        sex: Optional sex filter — "M" for male, "F" for female
        classification: Optional final classification code to filter by
        limit: Max number of results (default 20)
    """
    try:
        state = validate_state(state)
        validate_year(year, "SINAN")
    except ValueError as e:
        return str(e)

    disease_upper = disease.upper()
    if disease_upper not in SINAN_DISEASES:
        valid = sorted(SINAN_DISEASES.keys())
        return (
            f"Unknown disease code '{disease}'. "
            f"Valid codes: {valid}"
        )

    query = DiseaseQuery(
        state=state,
        year=year,
        disease=disease_upper,
        sex=sex,
        classification=classification,
        limit=limit,
    )

    try:
        df = _client.download_data(
            "SINAN", state, year, group=disease_upper
        )
    except FileNotFoundError as e:
        return f"Data not found: {e}"
    except ConnectionError as e:
        return f"Connection error: {e}"
    except Exception as e:
        return f"Unexpected error downloading data: {e}"

    result = aggregate_diseases(df, query)
    return format_diseases_result(result)
