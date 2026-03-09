"""MCP tool for comparing health indicators across states."""

from __future__ import annotations

import logging

from datasus_mcp.domain.aggregations import build_comparison_row
from datasus_mcp.domain.formatters import format_comparison_result
from datasus_mcp.domain.models import (
    ComparisonQuery,
    validate_state,
    validate_year,
)
from datasus_mcp.infrastructure.datasus_client import DatasusClient

logger = logging.getLogger(__name__)

_client = DatasusClient()

_INDICATOR_SYSTEM: dict[str, str] = {
    "mortality": "SIM",
    "births": "SINASC",
    "hospitalizations": "SIH",
}


def compare_indicators(
    indicator: str,
    states: list[str],
    year: int,
) -> str:
    """Compare a health indicator across multiple Brazilian states.

    Downloads data for each state and produces a comparison table.

    Args:
        indicator: The indicator to compare — "mortality", "births",
            or "hospitalizations"
        states: List of 2-letter state codes to compare (e.g. ["SP", "RJ"])
        year: Year of data (e.g. 2022)
    """
    indicator_lower = indicator.lower()
    system = _INDICATOR_SYSTEM.get(indicator_lower)
    if system is None:
        valid = sorted(_INDICATOR_SYSTEM.keys())
        return (
            f"Unknown indicator '{indicator}'. "
            f"Valid indicators: {valid}"
        )

    if len(states) < 2:
        return "Please provide at least 2 states to compare."

    validated_states: list[str] = []
    for s in states:
        try:
            validated_states.append(validate_state(s))
        except ValueError as e:
            return str(e)

    try:
        validate_year(year, system)
    except ValueError as e:
        return str(e)

    query = ComparisonQuery(
        indicator=indicator_lower,
        states=validated_states,
        year=year,
    )

    rows: list[dict] = []
    errors: list[str] = []

    for state in validated_states:
        try:
            df = _client.download_data(system, state, year)
            row = build_comparison_row(state, df, indicator_lower)
            rows.append(row)
        except FileNotFoundError:
            errors.append(f"{state}: no data available")
        except ConnectionError as e:
            errors.append(f"{state}: connection error — {e}")
        except Exception as e:
            logger.warning("Error fetching %s/%s: %s", system, state, e)
            errors.append(f"{state}: {e}")

    result = format_comparison_result(query, rows)

    if errors:
        result += "\n\n### Errors\n"
        for err in errors:
            result += f"\n- {err}"

    return result
