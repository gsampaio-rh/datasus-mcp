"""Domain models and constants for DATASUS information systems."""

from __future__ import annotations

from pydantic import BaseModel, field_validator


class SystemInfo(BaseModel):
    """Metadata about a DATASUS information system."""

    name: str
    full_name_pt: str
    full_name_en: str
    description: str
    coverage_start: int
    coverage_end: int
    source_document: str
    groups: dict[str, str]


class DataFile(BaseModel):
    """A single downloadable DATASUS data file."""

    system: str
    group: str
    state: str
    year: int
    filename: str

    @field_validator("state")
    @classmethod
    def validate_state(cls, v: str) -> str:
        if v not in BRAZILIAN_STATES:
            raise ValueError(f"Invalid state code '{v}'. Valid: {sorted(BRAZILIAN_STATES.keys())}")
        return v

    @field_validator("system")
    @classmethod
    def validate_system(cls, v: str) -> str:
        v_upper = v.upper()
        if v_upper not in SYSTEMS:
            raise ValueError(f"Invalid system '{v}'. Valid: {sorted(SYSTEMS.keys())}")
        return v_upper


class DataCoverage(BaseModel):
    """Describes what data is available for a system."""

    system: str
    states: list[str]
    years: list[int]
    description: str


class MortalityQuery(BaseModel):
    """Parameters for a mortality data query."""

    state: str
    year: int
    cause_icd10: str | None = None
    sex: str | None = None
    age_group: str | None = None
    limit: int = 20


class BirthsQuery(BaseModel):
    """Parameters for a births data query."""

    state: str
    year: int
    delivery_type: str | None = None
    sex: str | None = None
    limit: int = 20


class HospitalizationQuery(BaseModel):
    """Parameters for a hospital admissions query (SIH)."""

    state: str
    year: int
    diagnosis_icd10: str | None = None
    sex: str | None = None
    limit: int = 20


class FacilityQuery(BaseModel):
    """Parameters for a health facility search (CNES)."""

    state: str
    year: int
    facility_type: str | None = None
    search_term: str | None = None
    limit: int = 20


class DiseaseQuery(BaseModel):
    """Parameters for a notifiable disease query (SINAN)."""

    state: str
    year: int
    disease: str
    sex: str | None = None
    classification: str | None = None
    limit: int = 20


class VaccinationQuery(BaseModel):
    """Parameters for a vaccination coverage query (SI-PNI)."""

    state: str
    year: int
    vaccine: str | None = None
    sex: str | None = None
    limit: int = 20


class ComparisonQuery(BaseModel):
    """Parameters for comparing health indicators across states."""

    indicator: str
    states: list[str]
    year: int


class QueryResult(BaseModel):
    """Aggregated result from a DATASUS query."""

    system: str
    query_description: str
    total_records: int
    data: list[dict]


SYSTEMS: dict[str, SystemInfo] = {
    "SIM": SystemInfo(
        name="SIM",
        full_name_pt="Sistema de Informação sobre Mortalidade",
        full_name_en="Mortality Information System",
        description="Records all deaths occurring in Brazil, based on the Death Declaration (DO). "
        "Contains underlying cause of death (ICD-10), demographics, and municipality data.",
        coverage_start=1996,
        coverage_end=2024,
        source_document="Declaração de Óbito (DO)",
        groups={
            "DO": "Declarações de Óbito (Death Declarations)",
            "DOEXT": "Óbitos por Causas Externas (Deaths by External Causes)",
            "DOFET": "Óbitos Fetais (Fetal Deaths)",
            "DOINF": "Óbitos Infantis (Infant Deaths)",
            "DOMAT": "Óbitos Maternos (Maternal Deaths)",
        },
    ),
    "SINASC": SystemInfo(
        name="SINASC",
        full_name_pt="Sistema de Informações sobre Nascidos Vivos",
        full_name_en="Live Births Information System",
        description="Records all live births in Brazil, based on the Live Birth Declaration (DN). "
        "Contains birth weight, Apgar scores, gestational age, delivery type, and demographics.",
        coverage_start=1996,
        coverage_end=2024,
        source_document="Declaração de Nascido Vivo (DN)",
        groups={
            "DN": "Declarações de Nascidos Vivos (Live Birth Declarations)",
        },
    ),
    "SIH": SystemInfo(
        name="SIH",
        full_name_pt="Sistema de Informações Hospitalares",
        full_name_en="Hospital Information System",
        description="Records all SUS-funded hospital admissions via Hospital Authorization (AIH). "
        "Contains diagnoses (ICD-10), procedures, length of stay, costs, and outcomes.",
        coverage_start=2008,
        coverage_end=2024,
        source_document="Autorização de Internação Hospitalar (AIH)",
        groups={
            "RD": "AIH Reduzida (Reduced AIH)",
            "RJ": "AIH Rejeitada (Rejected AIH)",
            "SP": "Serviços Profissionais (Professional Services)",
        },
    ),
    "SIA": SystemInfo(
        name="SIA",
        full_name_pt="Sistema de Informações Ambulatoriais",
        full_name_en="Outpatient Information System",
        description="Records outpatient/ambulatory procedures funded by SUS. "
        "Includes both aggregate production (BPA) and high-complexity procedures (APAC).",
        coverage_start=2008,
        coverage_end=2024,
        source_document="Boletim de Produção Ambulatorial (BPA) / APAC",
        groups={
            "PA": "Produção Ambulatorial (Outpatient Production)",
            "BI": "Boletim Individualizado (Individual Bulletin)",
        },
    ),
    "SINAN": SystemInfo(
        name="SINAN",
        full_name_pt="Sistema de Informação de Agravos de Notificação",
        full_name_en="Notifiable Diseases Information System",
        description="Records cases of mandatory notification diseases including dengue, "
        "tuberculosis, HIV/AIDS, malaria, Zika, Chikungunya, and COVID-19.",
        coverage_start=2007,
        coverage_end=2024,
        source_document="Ficha Individual de Notificação (FIN)",
        groups={
            "DENG": "Dengue",
            "CHIK": "Chikungunya",
            "ZIKA": "Zika",
            "MALA": "Malária (Malaria)",
            "TUBE": "Tuberculose (Tuberculosis)",
            "HANS": "Hanseníase (Leprosy)",
            "ANIM": "Acidentes por Animais Peçonhentos (Venomous Animal Accidents)",
        },
    ),
    "CNES": SystemInfo(
        name="CNES",
        full_name_pt="Cadastro Nacional de Estabelecimentos de Saúde",
        full_name_en="National Health Facility Registry",
        description="Master registry of all health facilities in Brazil. Contains facility "
        "identification, location, services, specialties, equipment, and workforce.",
        coverage_start=2005,
        coverage_end=2024,
        source_document="Cadastro de Estabelecimento",
        groups={
            "ST": "Estabelecimentos (Facilities)",
            "PF": "Profissionais (Professionals)",
            "EP": "Equipamentos (Equipment)",
            "LT": "Leitos (Beds)",
            "SR": "Serviços (Services)",
        },
    ),
    "SI-PNI": SystemInfo(
        name="SI-PNI",
        full_name_pt="Sistema de Informação do Programa Nacional de Imunizações",
        full_name_en="National Immunization Program Information System",
        description="Records vaccination data from Brazil's National Immunization Program. "
        "Contains vaccine types, doses administered, coverage rates, and target populations.",
        coverage_start=1994,
        coverage_end=2025,
        source_document="Registro de Vacinação",
        groups={
            "CPNI": "Cobertura Vacinal (Vaccination Coverage)",
        },
    ),
    "SISAB": SystemInfo(
        name="SISAB",
        full_name_pt="Sistema de Informação em Saúde para a Atenção Básica",
        full_name_en="Primary Care Health Information System",
        description="Records primary care (atenção básica) activities and coverage across Brazil. "
        "Captures visits, procedures, and health conditions managed at the primary care level.",
        coverage_start=2007,
        coverage_end=2025,
        source_document="Relatórios de Atenção Básica",
        groups={
            "AB": "Atenção Básica (Primary Care)",
        },
    ),
}


BRAZILIAN_STATES: dict[str, str] = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AM": "Amazonas",
    "AP": "Amapá",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MG": "Minas Gerais",
    "MS": "Mato Grosso do Sul",
    "MT": "Mato Grosso",
    "PA": "Pará",
    "PB": "Paraíba",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "PR": "Paraná",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RO": "Rondônia",
    "RR": "Roraima",
    "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina",
    "SE": "Sergipe",
    "SP": "São Paulo",
    "TO": "Tocantins",
}


def validate_system(system: str) -> str:
    """Validate and normalize a system name. Returns uppercase name or raises ValueError."""
    normalized = system.upper().replace("-", "-")
    if normalized not in SYSTEMS:
        valid = sorted(SYSTEMS.keys())
        raise ValueError(f"Unknown system '{system}'. Valid systems: {valid}")
    return normalized


def validate_state(state: str) -> str:
    """Validate and normalize a state code. Returns uppercase code or raises ValueError."""
    normalized = state.upper()
    if normalized not in BRAZILIAN_STATES:
        valid = sorted(BRAZILIAN_STATES.keys())
        raise ValueError(f"Unknown state '{state}'. Valid state codes: {valid}")
    return normalized


def validate_year(year: int, system: str) -> int:
    """Validate that a year is within a system's coverage range."""
    info = SYSTEMS[validate_system(system)]
    if year < info.coverage_start or year > info.coverage_end:
        raise ValueError(
            f"Year {year} is outside {system} coverage range "
            f"({info.coverage_start}–{info.coverage_end})"
        )
    return year
