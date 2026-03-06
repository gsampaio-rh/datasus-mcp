"""Pure functions for aggregating DATASUS DataFrames into QueryResults."""

from __future__ import annotations

from typing import TYPE_CHECKING

from datasus_mcp.domain.models import BirthsQuery, MortalityQuery, QueryResult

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
