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

SIH_SCHEMA = [
    ("N_AIH", "str", "AIH number"),
    ("ANO_CMPT", "str", "Processing year"),
    ("MES_CMPT", "str", "Processing month"),
    ("ESPEC", "str", "Bed specialty"),
    ("MUNIC_RES", "str", "IBGE code of patient's residence"),
    ("MUNIC_MOV", "str", "IBGE code of hospital municipality"),
    ("SEXO", "int", "Sex (1=Male, 2=Female, 0/9=Unknown)"),
    ("NASC", "str", "Date of birth"),
    ("IDADE", "int", "Age"),
    ("DIAG_PRINC", "str", "Primary diagnosis (ICD-10)"),
    ("DIAG_SECUN", "str", "Secondary diagnosis (ICD-10)"),
    ("PROC_REA", "str", "Procedure code performed"),
    ("PROC_SOLIC", "str", "Procedure code requested"),
    ("DIAS_PERM", "int", "Length of stay in days"),
    ("VAL_TOT", "float", "Total cost in BRL"),
    ("VAL_SH", "float", "Hospital services cost"),
    ("VAL_SP", "float", "Professional services cost"),
    ("MORTE", "int", "Death during stay (0=No, 1=Yes)"),
    ("CNES", "str", "CNES facility code"),
    ("NATUREZA", "str", "Facility legal nature"),
    ("GESTAO", "str", "Management level"),
    ("IND_VDRL", "int", "VDRL test indicator"),
    ("COBRANCA", "str", "Billing type"),
    ("RACA_COR", "int", "Race/color"),
    ("COMPLEX", "str", "Complexity level"),
]

CNES_SCHEMA = [
    ("CNES", "str", "Facility CNES code"),
    ("FANTASIA", "str", "Trade name"),
    ("RAZAO_SOC", "str", "Legal name"),
    ("LOGRADOURO", "str", "Street address"),
    ("NUMERO", "str", "Street number"),
    ("COMPLEMENTO", "str", "Address complement"),
    ("BAIRRO", "str", "Neighborhood"),
    ("COD_CEP", "str", "ZIP code"),
    ("CODUFMUN", "str", "IBGE municipality code"),
    ("TP_UNID", "int", "Facility type code"),
    ("TURNO_AT", "str", "Operating hours"),
    ("NIV_HIER", "str", "Hierarchy level"),
    ("ESFERA_A", "int", "Administrative sphere (1=Federal, 2=State, 3=Municipal, 4=Private)"),
    ("NATUREZA", "str", "Legal nature"),
    ("TP_GESTAO", "str", "Management type"),
    ("VINC_SUS", "int", "SUS affiliation (1=Yes, 0=No)"),
    ("TP_PREST", "str", "Provider type"),
    ("QTLam64", "int", "Number of monitored beds"),
]

SINAN_SCHEMA = [
    ("NU_NOTIFIC", "str", "Notification number"),
    ("DT_NOTIFIC", "str", "Notification date (DDMMYYYY)"),
    ("SEM_NOT", "str", "Epidemiological week of notification"),
    ("NU_ANO", "str", "Notification year"),
    ("SG_UF_NOT", "str", "UF code of notification"),
    ("ID_MUNICIP", "str", "IBGE municipality code of notification"),
    ("ID_AGRAVO", "str", "Disease/condition code (ICD-10)"),
    ("DT_SIN_PRI", "str", "Symptoms onset date"),
    ("SEM_PRI", "str", "Epidemiological week of symptoms onset"),
    ("CS_SEXO", "str", "Sex (M=Male, F=Female, I=Unknown)"),
    ("NU_IDADE_N", "str", "Age (with type prefix)"),
    ("CS_RACA", "int", "Race/color"),
    ("CS_ESCOL_N", "int", "Education level"),
    ("CS_GESTANT", "int", "Pregnant (1-5=trimester, 6=NA, 9=Unknown)"),
    ("CLASSI_FIN", "int", "Final classification (1=Confirmed, 2=Discarded)"),
    ("EVOLUCAO", "int", "Outcome (1=Cure, 2=Death by disease, 3=Death other)"),
    ("DT_OBITO", "str", "Date of death (if applicable)"),
    ("DT_ENCERRA", "str", "Case closure date"),
    ("CRITERIO", "int", "Confirmation criterion"),
    ("HOSPITALIZ", "int", "Hospitalized (1=Yes, 2=No, 9=Unknown)"),
]

SIPNI_SCHEMA = [
    ("DT_VACINA", "str", "Vaccination date"),
    ("COD_DOSE", "str", "Dose code"),
    ("IMUNO", "str", "Immunobiological code"),
    ("DESC_IMUNO", "str", "Immunobiological description"),
    ("SG_UF", "str", "State (UF) code"),
    ("ID_MUNICIP", "str", "IBGE municipality code"),
    ("CS_SEXO", "str", "Sex (M=Male, F=Female, I=Unknown)"),
    ("NU_IDADE", "int", "Age"),
    ("TP_IDADE", "int", "Age type (1=Day, 2=Month, 3=Year)"),
    ("CS_RACA", "int", "Race/color"),
    ("LOTE", "str", "Vaccine batch number"),
    ("FABRICANTE", "str", "Manufacturer"),
]

_SCHEMAS: dict[str, list[tuple[str, str, str]]] = {
    "SIM": SIM_SCHEMA,
    "SINASC": SINASC_SCHEMA,
    "SIH": SIH_SCHEMA,
    "CNES": CNES_SCHEMA,
    "SINAN": SINAN_SCHEMA,
    "SI-PNI": SIPNI_SCHEMA,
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
