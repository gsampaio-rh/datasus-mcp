"""Lookup tools for ICD-10 codes and IBGE municipality codes."""

from __future__ import annotations

from datasus_mcp.infrastructure.dictionaries import ICD10Dictionary, MunicipioDictionary


def lookup_icd10(
    code: str | None = None,
    search_term: str | None = None,
) -> str:
    """Look up an ICD-10 code or search by disease name.

    Provide either a code (e.g. "I219") for exact lookup,
    or a search_term (e.g. "dengue") to find matching codes.

    Args:
        code: ICD-10 code for exact lookup (e.g. "I219", "A90")
        search_term: Disease/condition name to search (Portuguese or English)
    """
    if code is None and search_term is None:
        return "Please provide either a `code` or `search_term`."

    lines: list[str] = []

    if code:
        description = ICD10Dictionary.lookup(code)
        chapter = ICD10Dictionary.get_chapter(code)
        if description:
            lines.append(f"**{code.upper()}**: {description}")
            if chapter:
                lines.append(f"**Chapter:** {chapter}")
        else:
            lines.append(f"ICD-10 code `{code}` not found.")

    if search_term:
        results = ICD10Dictionary.search(search_term)
        if results:
            lines.append(f"### Search results for \"{search_term}\"")
            lines.append("")
            lines.append("| Code | Description |")
            lines.append("|------|-------------|")
            for entry in results:
                lines.append(f"| {entry['code']} | {entry['description']} |")
        else:
            lines.append(f"No ICD-10 entries found for \"{search_term}\".")

    return "\n".join(lines)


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
    if code is None and search_term is None:
        return "Please provide either a `code` or `search_term`."

    lines: list[str] = []

    if code:
        info = MunicipioDictionary.lookup(code)
        if info:
            lines.append(f"**{code}**: {info['name']} (UF: {info['uf_code']})")
        else:
            lines.append(f"Municipality code `{code}` not found.")

    if search_term:
        results = MunicipioDictionary.search(search_term, state=state)
        if results:
            lines.append(f"### Search results for \"{search_term}\"")
            lines.append("")
            lines.append("| Code | Name | UF |")
            lines.append("|------|------|----|")
            for entry in results:
                lines.append(
                    f"| {entry['code']} | {entry['name']} | {entry['uf_code']} |"
                )
        else:
            lines.append(f"No municipalities found for \"{search_term}\".")

    return "\n".join(lines)
