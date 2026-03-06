"""Data dictionary resources for DATASUS systems."""

from __future__ import annotations

from datasus_mcp.infrastructure.dictionaries import ICD10Dictionary

SIM_SCHEMA = [
    ("NUMERODO", "str", "Death Declaration number"),
    ("TIPOBITO", "int", "Death type (1=fetal, 2=non-fetal)"),
    ("DTOBITO", "str", "Date of death (DDMMYYYY)"),
    ("NATURAL", "str", "Naturality code"),
    ("CODMUNRES", "str", "IBGE code of residence municipality"),
    ("IDADE", "str", "Age code (1XX=minutes, 2XX=hours, 3XX=months, 4XX=years)"),
    ("SEXO", "int", "Sex (1=Male, 2=Female, 0/9=Unknown)"),
    ("RACACOR", "int", "Race/color (1=White, 2=Black, 3=Yellow, 4=Brown, 5=Indigenous)"),
    ("ESTCIV", "int", "Marital status"),
    ("ESC", "int", "Education level"),
    ("OCUP", "str", "Occupation code (CBO)"),
    ("CODMUNOCOR", "str", "IBGE code of death occurrence municipality"),
    ("LOCOCOR", "int", "Place of death (1=Hospital, 2=Other health, 3=Home, 4=Public, 5=Other)"),
    ("CAUSABAS", "str", "Underlying cause of death (ICD-10)"),
    ("CAUSABAS_O", "str", "Original underlying cause before coding"),
    ("LINHAA", "str", "Cause line A of death certificate"),
    ("LINHAB", "str", "Cause line B of death certificate"),
    ("LINHAC", "str", "Cause line C of death certificate"),
    ("LINHAD", "str", "Cause line D of death certificate"),
    ("LINHAII", "str", "Part II causes"),
    ("CIRCOBITO", "int", "Circumstance of death for external causes"),
    ("ACIDTRAB", "int", "Work accident (1=Yes, 2=No, 9=Unknown)"),
    ("GESTACAO", "int", "Gestational weeks"),
    ("PARTO", "int", "Delivery type for fetal deaths"),
    ("PESO", "int", "Birth weight in grams (fetal deaths)"),
]

SINASC_SCHEMA = [
    ("NUMERODN", "str", "Live Birth Declaration number"),
    ("CODMUNNASC", "str", "IBGE code of birth municipality"),
    ("LOCNASC", "int", "Birth place (1=Hospital, 2=Other health, 3=Home, 4=Other, 9=Unknown)"),
    ("IDADEMAE", "int", "Mother's age in years"),
    ("ESTCIVMAE", "int", "Mother's marital status"),
    ("ESCMAE", "int", "Mother's education level"),
    ("CODOCUPMAE", "str", "Mother's occupation (CBO)"),
    ("QTDFILVIVO", "int", "Previous live births"),
    ("QTDFILMORT", "int", "Previous fetal losses"),
    ("CODMUNRES", "str", "IBGE code of mother's residence municipality"),
    ("GESTACAO", "int", "Gestational weeks range"),
    ("GRAVIDEZ", "int", "Pregnancy type (1=Single, 2=Double, 3=Triple+, 9=Unknown)"),
    ("PARTO", "int", "Delivery type (1=Vaginal, 2=Cesarean, 9=Unknown)"),
    ("CONSULTAS", "int", "Prenatal visits range"),
    ("DTNASC", "str", "Date of birth (DDMMYYYY)"),
    ("SEXO", "int", "Sex (1=Male, 2=Female, 0/9=Unknown)"),
    ("APGAR1", "int", "Apgar score at 1 minute"),
    ("APGAR5", "int", "Apgar score at 5 minutes"),
    ("RACACOR", "int", "Race/color of newborn"),
    ("PESO", "int", "Birth weight in grams"),
    ("IDANOMAL", "int", "Congenital anomaly (1=Yes, 2=No, 9=Unknown)"),
    ("CODANOMAL", "str", "Anomaly ICD-10 code"),
    ("RACACORMAE", "int", "Mother's race/color"),
]

_SCHEMAS: dict[str, list[tuple[str, str, str]]] = {
    "SIM": SIM_SCHEMA,
    "SINASC": SINASC_SCHEMA,
}


def get_system_schema(system: str) -> str:
    """Return a markdown table of field names, types, and descriptions."""
    sys_upper = system.upper()
    schema = _SCHEMAS.get(sys_upper)
    if schema is None:
        available = ", ".join(sorted(_SCHEMAS.keys()))
        return f"Schema not available for `{system}`. Available: {available}"

    lines = [
        f"# {sys_upper} Data Schema",
        "",
        "| Field | Type | Description |",
        "|-------|------|-------------|",
    ]
    for field, ftype, desc in schema:
        lines.append(f"| {field} | {ftype} | {desc} |")
    return "\n".join(lines)


def get_icd10_chapters() -> str:
    """Return all ICD-10 chapters with code ranges as markdown."""
    chapters = ICD10Dictionary.get_chapters()
    lines = [
        "# ICD-10 Chapters",
        "",
        "| Chapter | Range | Description |",
        "|---------|-------|-------------|",
    ]
    for ch in chapters:
        lines.append(
            f"| {ch['chapter']} | {ch['start']}–{ch['end']} "
            f"| {ch['description']} |"
        )
    return "\n".join(lines)
