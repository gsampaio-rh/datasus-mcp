"""Pure functions for aggregating DATASUS DataFrames into QueryResults."""

from __future__ import annotations

from typing import TYPE_CHECKING

from datasus_mcp.domain.models import (
    BirthsQuery,
    DiseaseQuery,
    FacilityQuery,
    HospitalizationQuery,
    MortalityQuery,
    QueryResult,
    VaccinationQuery,
)

if TYPE_CHECKING:
    import pandas as pd


def decode_sex(code: int | str | float) -> str:
    """Convert DATASUS sex code to label."""
    _map = {1: "Masculino", 2: "Feminino", 0: "Ignorado", 9: "Ignorado"}
    try:
        return _map.get(int(float(code)), f"Código {code}")
    except (ValueError, TypeError):
        return "Ignorado"


def decode_delivery_type(code: int | str | float) -> str:
    """Convert SINASC PARTO code to label."""
    _map = {1: "Vaginal", 2: "Cesáreo", 9: "Ignorado"}
    try:
        return _map.get(int(float(code)), f"Código {code}")
    except (ValueError, TypeError):
        return "Ignorado"


def _filter_by_sex(df: pd.DataFrame, sex: str | None) -> pd.DataFrame:
    """Filter DataFrame by sex code if provided."""
    if sex is None:
        return df
    sex_upper = sex.upper()
    sex_code = {"M": 1, "F": 2}.get(sex_upper)
    if sex_code is None:
        return df
    col = "SEXO"
    if col not in df.columns:
        return df
    return df[df[col].astype(float).astype(int) == sex_code]


def _filter_by_icd10_prefix(
    df: pd.DataFrame, prefix: str | None
) -> pd.DataFrame:
    """Filter DataFrame by ICD-10 code prefix on the CAUSABAS column."""
    if prefix is None:
        return df
    col = "CAUSABAS"
    if col not in df.columns:
        return df
    normalized = prefix.upper().replace(".", "")
    return df[df[col].astype(str).str.upper().str.startswith(normalized)]


def aggregate_mortality(df: pd.DataFrame, query: MortalityQuery) -> QueryResult:
    """Group mortality data by underlying cause of death, count, sort desc."""
    filtered = _filter_by_sex(df, query.sex)
    filtered = _filter_by_icd10_prefix(filtered, query.cause_icd10)

    total = len(filtered)

    if "CAUSABAS" not in filtered.columns:
        return QueryResult(
            system="SIM",
            query_description=_mortality_description(query),
            total_records=total,
            data=[],
        )

    counts = (
        filtered["CAUSABAS"]
        .astype(str)
        .value_counts()
        .head(query.limit)
        .reset_index()
    )
    counts.columns = ["cause_code", "count"]

    rows = [
        {"cause_code": row["cause_code"], "count": int(row["count"])}
        for _, row in counts.iterrows()
    ]

    return QueryResult(
        system="SIM",
        query_description=_mortality_description(query),
        total_records=total,
        data=rows,
    )


def _mortality_description(query: MortalityQuery) -> str:
    parts = [f"Mortality in {query.state}, {query.year}"]
    if query.sex:
        parts.append(f"sex={query.sex}")
    if query.cause_icd10:
        parts.append(f"ICD-10 prefix={query.cause_icd10}")
    return ", ".join(parts)


def aggregate_births(df: pd.DataFrame, query: BirthsQuery) -> QueryResult:
    """Aggregate birth data with optional delivery type and sex filters."""
    filtered = _filter_by_sex(df, query.sex)

    if query.delivery_type:
        dt_code = {"vaginal": 1, "cesarean": 2, "cesáreo": 2}.get(
            query.delivery_type.lower()
        )
        if dt_code is not None and "PARTO" in filtered.columns:
            filtered = filtered[
                filtered["PARTO"].astype(float).astype(int) == dt_code
            ]

    total = len(filtered)

    rows: list[dict] = []

    if "PARTO" in filtered.columns:
        parto_counts = (
            filtered["PARTO"]
            .astype(float)
            .astype(int)
            .value_counts()
            .head(query.limit)
            .reset_index()
        )
        parto_counts.columns = ["delivery_code", "count"]
        for _, row in parto_counts.iterrows():
            rows.append({
                "delivery_type": decode_delivery_type(row["delivery_code"]),
                "delivery_code": int(row["delivery_code"]),
                "count": int(row["count"]),
            })

    return QueryResult(
        system="SINASC",
        query_description=_births_description(query),
        total_records=total,
        data=rows,
    )


def _births_description(query: BirthsQuery) -> str:
    parts = [f"Births in {query.state}, {query.year}"]
    if query.sex:
        parts.append(f"sex={query.sex}")
    if query.delivery_type:
        parts.append(f"delivery={query.delivery_type}")
    return ", ".join(parts)


# -- SIH (Hospitalizations) --------------------------------------------------

CNES_FACILITY_TYPES: dict[int, str] = {
    1: "Posto de Saúde",
    2: "Centro de Saúde / Unidade Básica",
    4: "Policlínica",
    5: "Hospital Geral",
    7: "Hospital Especializado",
    15: "Unidade Mista",
    20: "Pronto Socorro Geral",
    21: "Pronto Socorro Especializado",
    22: "Consultório Isolado",
    32: "Unidade Móvel Fluvial",
    36: "Clínica / Centro de Especialidade",
    39: "Unidade de Apoio Diagnose e Terapia (SADT)",
    40: "Unidade Móvel Terrestre",
    42: "Unidade Móvel de Nível Pré-Hospitalar",
    43: "Farmácia",
    50: "Unidade de Vigilância em Saúde",
    60: "Cooperativa ou Empresa de Cessão de Trabalhadores",
    61: "Centro de Parto Normal",
    62: "Hospital / Dia — Isolado",
    64: "Central de Regulação de Serviços de Saúde",
    67: "Laboratório Central de Saúde Pública — LACEN",
    68: "Central de Gestão em Saúde",
    69: "Centro de Atenção Hemoterapia / Hematológica",
    70: "Centro de Atenção Psicossocial",
    71: "Centro de Apoio à Saúde da Família",
    72: "Unidade de Atenção à Saúde Indígena",
    73: "Pronto Atendimento",
    74: "Polo Academia da Saúde",
    75: "Telessaúde",
    76: "Central de Abastecimento",
    77: "Serviço de Atenção Domiciliar Isolado (Home Care)",
    79: "Oficina Ortopédica",
    80: "Laboratório de Saúde Pública",
    81: "Central de Regulação Médica das Urgências",
    82: "Central de Notificação, Captação e Distrib de Órgãos",
    83: "Polo de Prevenção de Doenças e Agravos",
    84: "Centro de Imunização",
    85: "Centro de Referência em Saúde do Trabalhador",
}


def decode_facility_type(code: int | str | float) -> str:
    """Convert CNES facility type code to label."""
    try:
        return CNES_FACILITY_TYPES.get(
            int(float(code)), f"Tipo {int(float(code))}"
        )
    except (ValueError, TypeError):
        return "Desconhecido"


def _filter_by_icd10_column(
    df: pd.DataFrame, prefix: str | None, column: str
) -> pd.DataFrame:
    """Filter DataFrame by ICD-10 prefix on a given column."""
    if prefix is None:
        return df
    if column not in df.columns:
        return df
    normalized = prefix.upper().replace(".", "")
    return df[df[column].astype(str).str.upper().str.startswith(normalized)]


def aggregate_hospitalizations(
    df: pd.DataFrame, query: HospitalizationQuery
) -> QueryResult:
    """Group SIH data by primary diagnosis, count, sort desc."""
    filtered = _filter_by_sex(df, query.sex)
    filtered = _filter_by_icd10_column(
        filtered, query.diagnosis_icd10, "DIAG_PRINC"
    )

    total = len(filtered)
    diag_col = "DIAG_PRINC"

    if diag_col not in filtered.columns:
        return QueryResult(
            system="SIH",
            query_description=_hosp_description(query),
            total_records=total,
            data=[],
        )

    counts = (
        filtered[diag_col]
        .astype(str)
        .value_counts()
        .head(query.limit)
        .reset_index()
    )
    counts.columns = ["diagnosis_code", "count"]

    rows: list[dict] = []
    for _, row in counts.iterrows():
        entry: dict = {
            "diagnosis_code": row["diagnosis_code"],
            "count": int(row["count"]),
        }
        if "VAL_TOT" in filtered.columns:
            subset = filtered[
                filtered[diag_col].astype(str) == row["diagnosis_code"]
            ]
            entry["total_cost"] = float(
                subset["VAL_TOT"].astype(float).sum()
            )
        if "DIAS_PERM" in filtered.columns:
            subset = filtered[
                filtered[diag_col].astype(str) == row["diagnosis_code"]
            ]
            entry["avg_stay_days"] = round(
                float(subset["DIAS_PERM"].astype(float).mean()), 1
            )
        rows.append(entry)

    return QueryResult(
        system="SIH",
        query_description=_hosp_description(query),
        total_records=total,
        data=rows,
    )


def _hosp_description(query: HospitalizationQuery) -> str:
    parts = [f"Hospitalizations in {query.state}, {query.year}"]
    if query.sex:
        parts.append(f"sex={query.sex}")
    if query.diagnosis_icd10:
        parts.append(f"ICD-10 prefix={query.diagnosis_icd10}")
    return ", ".join(parts)


# -- CNES (Facilities) -------------------------------------------------------


def aggregate_facilities(
    df: pd.DataFrame, query: FacilityQuery
) -> QueryResult:
    """Aggregate CNES facility data by type, with optional filters."""
    filtered = df.copy()

    if query.facility_type:
        ftype_lower = query.facility_type.lower()
        type_code = None
        for code, label in CNES_FACILITY_TYPES.items():
            if ftype_lower in label.lower():
                type_code = code
                break
        if type_code is not None and "TP_UNID" in filtered.columns:
            filtered = filtered[
                filtered["TP_UNID"].astype(float).astype(int) == type_code
            ]

    if query.search_term and "FANTASIA" in filtered.columns:
        term = query.search_term.upper()
        filtered = filtered[
            filtered["FANTASIA"].astype(str).str.upper().str.contains(
                term, na=False
            )
        ]

    total = len(filtered)

    type_col = "TP_UNID"
    if type_col not in filtered.columns:
        return QueryResult(
            system="CNES",
            query_description=_facility_description(query),
            total_records=total,
            data=[],
        )

    counts = (
        filtered[type_col]
        .astype(float)
        .astype(int)
        .value_counts()
        .head(query.limit)
        .reset_index()
    )
    counts.columns = ["type_code", "count"]

    rows = [
        {
            "type_code": int(row["type_code"]),
            "type_name": decode_facility_type(row["type_code"]),
            "count": int(row["count"]),
        }
        for _, row in counts.iterrows()
    ]

    return QueryResult(
        system="CNES",
        query_description=_facility_description(query),
        total_records=total,
        data=rows,
    )


def _facility_description(query: FacilityQuery) -> str:
    parts = [f"Health facilities in {query.state}, {query.year}"]
    if query.facility_type:
        parts.append(f"type={query.facility_type}")
    if query.search_term:
        parts.append(f"search={query.search_term}")
    return ", ".join(parts)


# -- SINAN (Notifiable Diseases) ---------------------------------------------

SINAN_CLASSIFICATION: dict[int, str] = {
    1: "Confirmado",
    2: "Descartado",
    3: "Inconclusivo",
    5: "Confirmado — Critério Clínico-Epidemiológico",
    8: "Inconclusivo",
    10: "Confirmado — Dengue Clássico",
    11: "Confirmado — Dengue c/ Complicações",
    12: "Confirmado — FHD",
    13: "Confirmado — Síndrome do Choque da Dengue",
}

SINAN_EVOLUTION: dict[int, str] = {
    1: "Cura",
    2: "Óbito pelo agravo notificado",
    3: "Óbito por outras causas",
    9: "Ignorado",
}

SINAN_DISEASES: dict[str, str] = {
    "DENG": "Dengue",
    "CHIK": "Chikungunya",
    "ZIKA": "Zika",
    "MALA": "Malária",
    "TUBE": "Tuberculose",
    "HANS": "Hanseníase",
    "ANIM": "Acidentes por Animais Peçonhentos",
}


def decode_classification(code: int | str | float) -> str:
    """Convert SINAN classification code to label."""
    try:
        return SINAN_CLASSIFICATION.get(
            int(float(code)), f"Código {int(float(code))}"
        )
    except (ValueError, TypeError):
        return "Desconhecido"


def decode_evolution(code: int | str | float) -> str:
    """Convert SINAN evolution/outcome code to label."""
    try:
        return SINAN_EVOLUTION.get(
            int(float(code)), f"Código {int(float(code))}"
        )
    except (ValueError, TypeError):
        return "Desconhecido"


def _filter_by_sinan_sex(
    df: pd.DataFrame, sex: str | None
) -> pd.DataFrame:
    """Filter SINAN DataFrame by sex (uses CS_SEXO column: M/F/I)."""
    if sex is None:
        return df
    col = "CS_SEXO"
    if col not in df.columns:
        return _filter_by_sex(df, sex)
    return df[df[col].astype(str).str.upper() == sex.upper()]


def aggregate_diseases(
    df: pd.DataFrame, query: DiseaseQuery
) -> QueryResult:
    """Aggregate SINAN disease notification data."""
    filtered = _filter_by_sinan_sex(df, query.sex)

    if query.classification and "CLASSI_FIN" in filtered.columns:
        try:
            cls_code = int(query.classification)
            filtered = filtered[
                filtered["CLASSI_FIN"].astype(float).astype(int)
                == cls_code
            ]
        except ValueError:
            pass

    total = len(filtered)
    rows: list[dict] = []

    classi_col = "CLASSI_FIN"
    evol_col = "EVOLUCAO"

    if classi_col in filtered.columns and not filtered.empty:
        counts = (
            filtered[classi_col]
            .astype(float)
            .astype(int)
            .value_counts()
            .head(query.limit)
            .reset_index()
        )
        counts.columns = ["classification_code", "count"]
        for _, row in counts.iterrows():
            entry: dict = {
                "classification": decode_classification(
                    row["classification_code"]
                ),
                "classification_code": int(row["classification_code"]),
                "count": int(row["count"]),
            }
            rows.append(entry)

    if evol_col in filtered.columns and not filtered.empty:
        evol_counts = (
            filtered[evol_col]
            .dropna()
            .astype(float)
            .astype(int)
            .value_counts()
            .head(query.limit)
            .reset_index()
        )
        evol_counts.columns = ["evolution_code", "count"]
        evolution_summary = [
            {
                "outcome": decode_evolution(row["evolution_code"]),
                "count": int(row["count"]),
            }
            for _, row in evol_counts.iterrows()
        ]
        if rows:
            rows[0]["evolution_summary"] = evolution_summary

    return QueryResult(
        system="SINAN",
        query_description=_disease_description(query),
        total_records=total,
        data=rows,
    )


def _disease_description(query: DiseaseQuery) -> str:
    disease_name = SINAN_DISEASES.get(
        query.disease.upper(), query.disease
    )
    parts = [f"{disease_name} notifications in {query.state}, {query.year}"]
    if query.sex:
        parts.append(f"sex={query.sex}")
    if query.classification:
        parts.append(f"classification={query.classification}")
    return ", ".join(parts)


# -- SI-PNI (Vaccinations) ---------------------------------------------------


def aggregate_vaccinations(
    df: pd.DataFrame, query: VaccinationQuery
) -> QueryResult:
    """Aggregate SI-PNI vaccination data by immunobiological."""
    filtered = _filter_by_sinan_sex(df, query.sex)

    imuno_col = None
    for candidate in ("IMUNO", "COD_IMUNO", "DESC_IMUNO", "TP_DOSE"):
        if candidate in filtered.columns:
            imuno_col = candidate
            break

    if query.vaccine and imuno_col and imuno_col in filtered.columns:
        term = query.vaccine.upper()
        filtered = filtered[
            filtered[imuno_col]
            .astype(str)
            .str.upper()
            .str.contains(term, na=False)
        ]

    total = len(filtered)
    rows: list[dict] = []

    if imuno_col and imuno_col in filtered.columns and not filtered.empty:
        counts = (
            filtered[imuno_col]
            .astype(str)
            .value_counts()
            .head(query.limit)
            .reset_index()
        )
        counts.columns = ["vaccine", "count"]
        for _, row in counts.iterrows():
            rows.append({
                "vaccine": str(row["vaccine"]),
                "count": int(row["count"]),
            })

    return QueryResult(
        system="SI-PNI",
        query_description=_vaccination_description(query),
        total_records=total,
        data=rows,
    )


def _vaccination_description(query: VaccinationQuery) -> str:
    parts = [f"Vaccinations in {query.state}, {query.year}"]
    if query.vaccine:
        parts.append(f"vaccine={query.vaccine}")
    if query.sex:
        parts.append(f"sex={query.sex}")
    return ", ".join(parts)


# -- Cross-system Comparison -------------------------------------------------


def build_comparison_row(
    state: str,
    df: pd.DataFrame,
    indicator: str,
) -> dict:
    """Extract a single indicator value from a DataFrame for one state."""
    row: dict = {"state": state, "total_records": len(df)}

    if indicator == "mortality":
        row["metric"] = "deaths"
        row["value"] = len(df)
    elif indicator == "births":
        row["metric"] = "live births"
        row["value"] = len(df)
        if "PARTO" in df.columns:
            cesarean = len(
                df[df["PARTO"].astype(float).astype(int) == 2]
            )
            total = len(df)
            row["cesarean_rate"] = (
                round(cesarean / total * 100, 1) if total else 0
            )
    elif indicator == "hospitalizations":
        row["metric"] = "admissions"
        row["value"] = len(df)
        if "VAL_TOT" in df.columns:
            row["total_cost"] = float(
                df["VAL_TOT"].astype(float).sum()
            )
        if "DIAS_PERM" in df.columns:
            row["avg_stay"] = round(
                float(df["DIAS_PERM"].astype(float).mean()), 1
            )
    else:
        row["metric"] = indicator
        row["value"] = len(df)

    return row
