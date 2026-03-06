"""Format QueryResult objects into markdown text for MCP tool responses."""

from __future__ import annotations

from datasus_mcp.domain.models import QueryResult
from datasus_mcp.infrastructure.dictionaries import ICD10Dictionary


def _format_number(n: int) -> str:
    """Format a number with thousands separator (Brazilian convention)."""
    return f"{n:,}".replace(",", ".")


def format_mortality_result(result: QueryResult) -> str:
    """Format a mortality QueryResult as a markdown table."""
    lines = [
        f"## {result.query_description}",
        f"**Total records:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No records found matching the criteria.")
        return "\n".join(lines)

    lines.append("| # | ICD-10 | Description | Deaths |")
    lines.append("|---|--------|-------------|--------|")

    for i, row in enumerate(result.data, 1):
        code = row["cause_code"]
        desc = ICD10Dictionary.lookup(code) or code
        count = _format_number(row["count"])
        lines.append(f"| {i} | {code} | {desc} | {count} |")

    return "\n".join(lines)


def format_births_result(result: QueryResult) -> str:
    """Format a births QueryResult as a markdown table."""
    lines = [
        f"## {result.query_description}",
        f"**Total records:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No records found matching the criteria.")
        return "\n".join(lines)

    lines.append("| Delivery Type | Count | Percentage |")
    lines.append("|---------------|-------|------------|")

    total = sum(row["count"] for row in result.data)
    for row in result.data:
        dtype = row["delivery_type"]
        count = _format_number(row["count"])
        pct = f"{row['count'] / total * 100:.1f}%" if total > 0 else "—"
        lines.append(f"| {dtype} | {count} | {pct} |")

    return "\n".join(lines)
