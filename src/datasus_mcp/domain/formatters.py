"""Format QueryResult objects into markdown text for MCP tool responses."""

from __future__ import annotations

from datasus_mcp.domain.models import ComparisonQuery, QueryResult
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


def format_hospitalizations_result(result: QueryResult) -> str:
    """Format a hospitalizations QueryResult as a markdown table."""
    lines = [
        f"## {result.query_description}",
        f"**Total admissions:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No records found matching the criteria.")
        return "\n".join(lines)

    has_cost = any("total_cost" in r for r in result.data)
    has_stay = any("avg_stay_days" in r for r in result.data)

    header = "| # | ICD-10 | Description | Admissions |"
    separator = "|---|--------|-------------|------------|"
    if has_cost:
        header += " Total Cost (R$) |"
        separator += "-----------------|"
    if has_stay:
        header += " Avg Stay (days) |"
        separator += "-----------------|"

    lines.append(header)
    lines.append(separator)

    for i, row in enumerate(result.data, 1):
        code = row["diagnosis_code"]
        desc = ICD10Dictionary.lookup(code) or code
        count = _format_number(row["count"])
        line = f"| {i} | {code} | {desc} | {count} |"
        if has_cost:
            cost = row.get("total_cost", 0)
            line += f" {cost:,.2f} |".replace(",", "X").replace(".", ",").replace("X", ".")
        if has_stay:
            stay = row.get("avg_stay_days", 0)
            line += f" {stay} |"
        lines.append(line)

    return "\n".join(lines)


def format_facilities_result(result: QueryResult) -> str:
    """Format a CNES facilities QueryResult as a markdown table."""
    lines = [
        f"## {result.query_description}",
        f"**Total facilities:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No facilities found matching the criteria.")
        return "\n".join(lines)

    lines.append("| # | Type | Count | Percentage |")
    lines.append("|---|------|-------|------------|")

    total = sum(row["count"] for row in result.data)
    for i, row in enumerate(result.data, 1):
        name = row["type_name"]
        count = _format_number(row["count"])
        pct = f"{row['count'] / total * 100:.1f}%" if total > 0 else "—"
        lines.append(f"| {i} | {name} | {count} | {pct} |")

    return "\n".join(lines)


def format_diseases_result(result: QueryResult) -> str:
    """Format a SINAN disease notifications QueryResult as markdown."""
    lines = [
        f"## {result.query_description}",
        f"**Total notifications:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No notifications found matching the criteria.")
        return "\n".join(lines)

    lines.append("| # | Classification | Count | Percentage |")
    lines.append("|---|---------------|-------|------------|")

    total = sum(row["count"] for row in result.data)
    for i, row in enumerate(result.data, 1):
        cls = row["classification"]
        count = _format_number(row["count"])
        pct = f"{row['count'] / total * 100:.1f}%" if total > 0 else "—"
        lines.append(f"| {i} | {cls} | {count} | {pct} |")

    first = result.data[0] if result.data else {}
    if "evolution_summary" in first:
        lines.append("")
        lines.append("### Outcomes")
        lines.append("")
        lines.append("| Outcome | Count |")
        lines.append("|---------|-------|")
        for ev in first["evolution_summary"]:
            lines.append(
                f"| {ev['outcome']} | {_format_number(ev['count'])} |"
            )

    return "\n".join(lines)


def format_vaccinations_result(result: QueryResult) -> str:
    """Format a SI-PNI vaccinations QueryResult as markdown."""
    lines = [
        f"## {result.query_description}",
        f"**Total doses:** {_format_number(result.total_records)}",
        "",
    ]

    if not result.data:
        lines.append("No vaccination records found matching the criteria.")
        return "\n".join(lines)

    lines.append("| # | Vaccine / Immunobiological | Doses | Percentage |")
    lines.append("|---|---------------------------|-------|------------|")

    total = sum(row["count"] for row in result.data)
    for i, row in enumerate(result.data, 1):
        vaccine = row["vaccine"]
        count = _format_number(row["count"])
        pct = f"{row['count'] / total * 100:.1f}%" if total > 0 else "—"
        lines.append(f"| {i} | {vaccine} | {count} | {pct} |")

    return "\n".join(lines)


def format_comparison_result(
    query: ComparisonQuery,
    rows: list[dict],
) -> str:
    """Format a cross-state comparison as a markdown table."""
    lines = [
        f"## Comparison: {query.indicator} across states, {query.year}",
        "",
    ]

    if not rows:
        lines.append("No data available for comparison.")
        return "\n".join(lines)

    indicator = query.indicator.lower()
    if indicator == "births":
        lines.append(
            "| State | Live Births | Cesarean Rate |"
        )
        lines.append("|-------|-------------|---------------|")
        for r in rows:
            births = _format_number(r["value"])
            c_rate = f"{r.get('cesarean_rate', 0)}%"
            lines.append(f"| {r['state']} | {births} | {c_rate} |")
    elif indicator == "hospitalizations":
        lines.append(
            "| State | Admissions | Total Cost (R$) | Avg Stay (days) |"
        )
        lines.append(
            "|-------|------------|-----------------|-----------------|"
        )
        for r in rows:
            admissions = _format_number(r["value"])
            cost = r.get("total_cost", 0)
            cost_str = (
                f"{cost:,.2f}"
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
            )
            stay = r.get("avg_stay", 0)
            lines.append(
                f"| {r['state']} | {admissions} | {cost_str} | {stay} |"
            )
    else:
        metric = rows[0].get("metric", indicator) if rows else indicator
        lines.append(f"| State | {metric.title()} |")
        lines.append("|-------|--------|")
        for r in rows:
            val = _format_number(r["value"])
            lines.append(f"| {r['state']} | {val} |")

    return "\n".join(lines)
