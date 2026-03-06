"""Thin wrapper around PySUS for accessing DATASUS FTP data."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Protocol

from datasus_mcp.domain.models import (
    SYSTEMS,
    DataCoverage,
    DataFile,
    validate_state,
    validate_system,
    validate_year,
)
from datasus_mcp.infrastructure.cache import (
    cache_dataframe,
    get_cached_dataframe,
)

if TYPE_CHECKING:
    import pandas as pd

logger = logging.getLogger(__name__)

# PySUS uses different group names from our SYSTEMS registry.
# This maps our system names to {our_group: pysus_group}.
_PYSUS_GROUP_MAP: dict[str, dict[str, str]] = {
    "SIM": {"DO": "CID10", "DOEXT": "CID10", "DOFET": "CID10",
            "DOINF": "CID10", "DOMAT": "CID10"},
    "SINASC": {"DN": "DN"},
}


class DataSourcePort(Protocol):
    """Port interface for DATASUS data access — domain layer depends on this."""

    def list_files(
        self, system: str, state: str | None = None, year: int | None = None
    ) -> list[DataFile]: ...

    def get_coverage(self, system: str) -> DataCoverage: ...

    def download_data(
        self, system: str, state: str, year: int
    ) -> pd.DataFrame: ...


def _get_pysus_db(system: str):
    """Lazy-import PySUS database classes to avoid import-time FTP."""
    system = validate_system(system)

    if system == "SIM":
        from pysus.ftp.databases.sim import SIM
        return SIM().load()
    elif system == "SINASC":
        from pysus.ftp.databases.sinasc import SINASC
        return SINASC().load()
    elif system == "SIH":
        from pysus.ftp.databases.sih import SIH
        return SIH().load()
    elif system == "SIA":
        from pysus.ftp.databases.sia import SIA
        return SIA().load()
    elif system == "SINAN":
        from pysus.ftp.databases.sinan import SINAN
        return SINAN().load()
    elif system == "CNES":
        from pysus.ftp.databases.cnes import CNES
        return CNES().load()
    else:
        raise ValueError(
            f"PySUS adapter not implemented for '{system}'"
        )


def _resolve_pysus_group(system: str, group: str) -> str:
    """Map our group code to the one PySUS expects."""
    sys_map = _PYSUS_GROUP_MAP.get(system, {})
    return sys_map.get(group, group)


class DatasusClient:
    """Adapter wrapping PySUS to implement DataSourcePort."""

    def list_files(
        self,
        system: str,
        state: str | None = None,
        year: int | None = None,
    ) -> list[DataFile]:
        system = validate_system(system)
        info = SYSTEMS[system]

        if state is not None:
            state = validate_state(state)

        try:
            db = _get_pysus_db(system)
        except ValueError:
            return self._list_files_from_registry(system, state, year)

        results: list[DataFile] = []
        for group_code in info.groups:
            try:
                pysus_group = _resolve_pysus_group(system, group_code)
                kwargs: dict = {}
                if state:
                    kwargs["uf"] = state
                if year:
                    kwargs["year"] = year

                files = db.get_files(pysus_group, **kwargs)
                for f in files:
                    fname = (
                        str(f) if not hasattr(f, "basename") else f.basename
                    )
                    results.append(
                        DataFile(
                            system=system,
                            group=group_code,
                            state=state or "BR",
                            year=year or 0,
                            filename=fname,
                        )
                    )
            except Exception as e:
                logger.warning(
                    "Failed to list %s/%s: %s", system, group_code, e
                )
                continue

        return results

    def _list_files_from_registry(
        self,
        system: str,
        state: str | None,
        year: int | None,
    ) -> list[DataFile]:
        """Fallback: synthetic file list from the static registry."""
        info = SYSTEMS[system]
        results: list[DataFile] = []

        states = [state] if state else ["BR"]
        years = (
            [year]
            if year
            else list(range(info.coverage_start, info.coverage_end + 1))
        )

        for group_code in info.groups:
            for s in states:
                for y in years:
                    results.append(
                        DataFile(
                            system=system,
                            group=group_code,
                            state=s,
                            year=y,
                            filename=f"{group_code}{s}{y}.dbc",
                        )
                    )
        return results

    def download_data(
        self, system: str, state: str, year: int
    ) -> pd.DataFrame:
        """Download DATASUS data and return a DataFrame.

        Uses parquet cache to avoid repeated downloads.
        """
        import pandas as pd

        system = validate_system(system)
        state = validate_state(state)
        validate_year(year, system)

        cached = get_cached_dataframe(system, state, year)
        if cached is not None:
            return cached

        db = _get_pysus_db(system)
        info = SYSTEMS[system]

        # Use first group that has data in PySUS
        first_group = next(iter(info.groups))
        pysus_group = _resolve_pysus_group(system, first_group)

        files = db.get_files(pysus_group, uf=state, year=year)
        if not files:
            raise FileNotFoundError(
                f"No files found for {system}/{state}/{year}"
            )

        dfs: list[pd.DataFrame] = []
        for f in files:
            parquet = f.download()
            df = parquet.to_dataframe()
            dfs.append(df)

        combined = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
        cache_dataframe(combined, system, state, year)
        return combined

    def get_coverage(self, system: str) -> DataCoverage:
        system = validate_system(system)
        info = SYSTEMS[system]

        return DataCoverage(
            system=system,
            states=sorted(
                [
                    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES",
                    "GO", "MA", "MG", "MS", "MT", "PA", "PB", "PE",
                    "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC",
                    "SE", "SP", "TO",
                ]
            ),
            years=list(range(info.coverage_start, info.coverage_end + 1)),
            description=info.description,
        )
