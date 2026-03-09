"""DATASUS MCP Server — access Brazilian public health data through MCP."""

from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import FastMCP

from datasus_mcp.domain.models import (
    BRAZILIAN_STATES,
    SYSTEMS,
    validate_state,
    validate_system,
    validate_year,
)
from datasus_mcp.infrastructure.datasus_client import DatasusClient
from datasus_mcp.prompts.templates import (
    disease_surveillance as _disease_surveillance,
)
from datasus_mcp.prompts.templates import (
    facility_assessment as _facility_assessment,
)
from datasus_mcp.prompts.templates import (
    hospital_utilization_analysis as _hospital_utilization,
)
from datasus_mcp.prompts.templates import (
    maternal_health_analysis as _maternal_health,
)
from datasus_mcp.prompts.templates import (
    mortality_investigation as _mortality_investigation,
)
from datasus_mcp.prompts.templates import (
    regional_comparison as _regional_comparison,
)
from datasus_mcp.prompts.templates import (
    vaccination_coverage as _vaccination_coverage,
)
from datasus_mcp.resources.schemas import (
    get_icd10_chapters as _get_icd10_chapters,
)
from datasus_mcp.resources.schemas import (
    get_system_schema as _get_system_schema,
)
from datasus_mcp.tools.births import query_births as _query_births
from datasus_mcp.tools.comparisons import (
    compare_indicators as _compare_indicators,
)
from datasus_mcp.tools.diseases import query_diseases as _query_diseases
from datasus_mcp.tools.facilities import (
    search_facilities as _search_facilities,
)
from datasus_mcp.tools.hospitalizations import (
    query_hospitalizations as _query_hospitalizations,
)
from datasus_mcp.tools.lookups import (
    lookup_icd10 as _lookup_icd10,
)
from datasus_mcp.tools.lookups import (
    lookup_municipality as _lookup_municipality,
)
from datasus_mcp.tools.mortality import query_mortality as _query_mortality
from datasus_mcp.tools.vaccinations import (
    query_vaccinations as _query_vaccinations,
)

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "datasus-mcp",
    instructions=(
        "This server provides access to Brazilian public health data from DATASUS "
        "(Departamento de Informática do SUS). Use the available tools to query "
        "mortality, births, hospitalizations, health facilities, look up ICD-10 "
        "codes and municipalities, and list available data files. Resources provide "
        "system schemas and reference data. Prompts guide common analysis workflows."
    ),
)

_client = DatasusClient()


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def list_available_data(
    system: str,
    state: str | None = None,
    year: int | None = None,
) -> str:
    """List available DATASUS data files for a given information system.

    Args:
        system: DATASUS system name (SIM, SINASC, SIH, SIA, SINAN, CNES, SI-PNI, SISAB)
        state: Optional 2-letter state code (UF), e.g. "SP", "RJ", "MG"
        year: Optional year to filter by
    """
    try:
        system = validate_system(system)
    except ValueError as e:
        return str(e)

    if state is not None:
        try:
            state = validate_state(state)
        except ValueError as e:
            return str(e)

    if year is not None:
        try:
            validate_year(year, system)
        except ValueError as e:
            return str(e)

    info = SYSTEMS[system]
    coverage = _client.get_coverage(system)

    lines = [
        f"## {info.name} — {info.full_name_en}",
        f"**Portuguese:** {info.full_name_pt}",
        f"**Description:** {info.description}",
        f"**Source document:** {info.source_document}",
        f"**Coverage:** {info.coverage_start}–{info.coverage_end}",
        f"**Available states:** {len(coverage.states)} (all Brazilian states)",
        "",
        "### Data Groups",
    ]

    for code, desc in info.groups.items():
        lines.append(f"- **{code}**: {desc}")

    if state or year:
        lines.append("")
        filter_parts = []
        if state:
            state_name = BRAZILIAN_STATES.get(state, state)
            filter_parts.append(f"state={state} ({state_name})")
        if year:
            filter_parts.append(f"year={year}")
        lines.append(f"### Filtered by: {', '.join(filter_parts)}")

        try:
            files = _client.list_files(system, state=state, year=year)
            lines.append(f"**Files found:** {len(files)}")
            if files:
                lines.append("")
                for f in files[:50]:
                    lines.append(f"- `{f.filename}` (group: {f.group})")
                if len(files) > 50:
                    lines.append(
                        f"- ... and {len(files) - 50} more files"
                    )
        except Exception as e:
            lines.append(f"**Error listing files:** {e}")

    return "\n".join(lines)


@mcp.tool()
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
        cause_icd10: Optional ICD-10 prefix to filter (e.g. "I21" for heart attacks)
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    return _query_mortality(state, year, cause_icd10, sex, limit)


@mcp.tool()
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
    return _query_births(state, year, delivery_type, sex, limit)


@mcp.tool()
def query_hospitalizations(
    state: str,
    year: int,
    diagnosis_icd10: str | None = None,
    sex: str | None = None,
    limit: int = 20,
) -> str:
    """Query hospital admission records from SIH (Hospital Information System).

    Returns top diagnoses with admission counts, average stay, and costs.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        diagnosis_icd10: Optional ICD-10 prefix to filter (e.g. "I21")
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    return _query_hospitalizations(state, year, diagnosis_icd10, sex, limit)


@mcp.tool()
def search_facilities(
    state: str,
    year: int,
    facility_type: str | None = None,
    search_term: str | None = None,
    limit: int = 20,
) -> str:
    """Search health facilities from CNES (National Health Facility Registry).

    Returns facility counts by type for a state and year.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        facility_type: Optional type filter (e.g. "Hospital", "UBS")
        search_term: Optional facility name search (partial match)
        limit: Max number of result categories (default 20)
    """
    return _search_facilities(state, year, facility_type, search_term, limit)


@mcp.tool()
def lookup_icd10(
    code: str | None = None,
    search_term: str | None = None,
) -> str:
    """Look up an ICD-10 code or search by disease name.

    Provide either a code (e.g. "I219") for exact lookup,
    or a search_term (e.g. "dengue") to find matching codes.

    Args:
        code: ICD-10 code for exact lookup (e.g. "I219", "A90")
        search_term: Disease/condition name to search (Portuguese)
    """
    return _lookup_icd10(code, search_term)


@mcp.tool()
def lookup_municipality(
    code: str | None = None,
    search_term: str | None = None,
    state: str | None = None,
) -> str:
    """Look up an IBGE municipality code or search by city name.

    Provide either a code (e.g. "3550308") for exact lookup,
    or a search_term (e.g. "São Paulo") to find matching cities.

    Args:
        code: 7-digit IBGE municipality code
        search_term: City name to search (partial matches accepted)
        state: Optional 2-digit UF code to filter search results
    """
    return _lookup_municipality(code, search_term, state)


@mcp.tool()
def query_diseases(
    state: str,
    year: int,
    disease: str,
    sex: str | None = None,
    classification: str | None = None,
    limit: int = 20,
) -> str:
    """Query notifiable disease records from SINAN.

    Returns case counts by classification and outcomes for diseases
    like Dengue, Chikungunya, Zika, Malaria, Tuberculosis, and others.

    Args:
        state: 2-letter Brazilian state code (e.g. "SP", "RJ")
        year: Year of data (e.g. 2021, 2022)
        disease: Disease code (DENG, CHIK, ZIKA, MALA, TUBE, HANS, ANIM)
        sex: Optional sex filter — "M" for male, "F" for female
        classification: Optional classification code to filter
        limit: Max number of results (default 20)
    """
    return _query_diseases(state, year, disease, sex, classification, limit)


@mcp.tool()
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
        vaccine: Optional vaccine name to filter (partial match)
        sex: Optional sex filter — "M" for male, "F" for female
        limit: Max number of results (default 20)
    """
    return _query_vaccinations(state, year, vaccine, sex, limit)


@mcp.tool()
def compare_indicators(
    indicator: str,
    states: list[str],
    year: int,
) -> str:
    """Compare a health indicator across multiple Brazilian states.

    Downloads data for each state and returns a comparison table.

    Args:
        indicator: What to compare — "mortality", "births",
            or "hospitalizations"
        states: List of 2-letter state codes (e.g. ["SP", "RJ", "MG"])
        year: Year of data (e.g. 2022)
    """
    return _compare_indicators(indicator, states, year)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------


@mcp.resource("datasus://references/states")
def get_states() -> str:
    """List all 27 Brazilian states with their 2-letter UF codes."""
    lines = ["# Brazilian States (UF Codes)", ""]
    for uf in sorted(BRAZILIAN_STATES.keys()):
        lines.append(f"- **{uf}**: {BRAZILIAN_STATES[uf]}")
    return "\n".join(lines)


@mcp.resource("datasus://references/systems")
def get_systems() -> str:
    """List all DATASUS information systems with descriptions and coverage."""
    lines = ["# DATASUS Information Systems", ""]
    for name, info in sorted(SYSTEMS.items()):
        lines.append(f"## {name} — {info.full_name_en}")
        lines.append(f"**Portuguese:** {info.full_name_pt}")
        lines.append(f"**Description:** {info.description}")
        lines.append(f"**Coverage:** {info.coverage_start}–{info.coverage_end}")
        lines.append(f"**Source:** {info.source_document}")
        lines.append(f"**Groups:** {', '.join(info.groups.keys())}")
        lines.append("")
    return "\n".join(lines)


@mcp.resource("datasus://systems/{system}/coverage")
def get_system_coverage(system: str) -> str:
    """Get detailed coverage information for a specific DATASUS system."""
    try:
        system = validate_system(system)
    except ValueError as e:
        return str(e)

    coverage = _client.get_coverage(system)
    return json.dumps(coverage.model_dump(), indent=2, ensure_ascii=False)


@mcp.resource("datasus://systems/{system}/schema")
def get_system_schema(system: str) -> str:
    """Variable names, types, and descriptions for a DATASUS system."""
    return _get_system_schema(system)


@mcp.resource("datasus://references/icd10/chapters")
def get_icd10_chapters() -> str:
    """ICD-10 chapter listing with code ranges."""
    return _get_icd10_chapters()


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------


@mcp.prompt()
def epidemiological_analysis(
    topic: str, region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a general epidemiological analysis using DATASUS data."""
    return (
        f"Conduct an epidemiological analysis about '{topic}' "
        f"in {region} for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `list_available_data` to check which DATASUS systems have relevant data\n"
        "2. Use `query_mortality` or `query_births` to get the actual data\n"
        "3. Use `query_hospitalizations` for hospital admission patterns\n"
        "4. Use `query_diseases` for notifiable disease surveillance (SINAN)\n"
        "5. Use `query_vaccinations` for immunization data (SI-PNI)\n"
        "6. Use `compare_indicators` for cross-state comparisons\n"
        "7. Use `lookup_icd10` to understand any ICD-10 codes in the results\n"
        "8. Use `lookup_municipality` to decode municipality codes\n"
        "9. Analyze trends, demographics, and geographic distribution\n"
        "10. Present findings with context and caveats about data quality"
    )


@mcp.prompt()
def mortality_investigation(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a mortality investigation using SIM data."""
    return _mortality_investigation(region, period)


@mcp.prompt()
def maternal_health_analysis(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a maternal and neonatal health analysis."""
    return _maternal_health(region, period)


@mcp.prompt()
def hospital_utilization_analysis(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a hospital utilization and cost analysis using SIH data."""
    return _hospital_utilization(region, period)


@mcp.prompt()
def facility_assessment(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a health facility infrastructure assessment using CNES."""
    return _facility_assessment(region, period)


@mcp.prompt()
def disease_surveillance(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a disease surveillance analysis using SINAN data."""
    return _disease_surveillance(region, period)


@mcp.prompt()
def vaccination_coverage(
    region: str = "Brasil", period: str = "último ano"
) -> str:
    """Guide a vaccination coverage analysis using SI-PNI data."""
    return _vaccination_coverage(region, period)


@mcp.prompt()
def regional_comparison(
    indicator: str = "mortality", period: str = "último ano"
) -> str:
    """Guide a multi-state health indicator comparison."""
    return _regional_comparison(indicator, period)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Run the DATASUS MCP server."""
    import argparse

    parser = argparse.ArgumentParser(
        description="DATASUS MCP Server"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport protocol (default: stdio)",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host for HTTP transport (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for HTTP transport (default: 8000)",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)

    if args.transport == "streamable-http":
        mcp.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
        )
    else:
        mcp.run(transport="stdio")
