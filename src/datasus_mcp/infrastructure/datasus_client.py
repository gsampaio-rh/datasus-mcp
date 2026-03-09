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
    "SIH": {"RD": "RD", "RJ": "RJ", "SP": "SP"},
    "CNES": {"ST": "ST", "PF": "PF", "EP": "EP", "LT": "LT", "SR": "SR"},
    "SINAN": {
        "DENG": "DENG", "CHIK": "CHIK", "ZIKA": "ZIKA",
        "MALA": "MALA", "TUBE": "TUBE", "HANS": "HANS", "ANIM": "ANIM",
    },
    "SI-PNI": {"CPNI": "CPNI"},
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
    elif system == "SI-PNI":
        try:
            from pysus.ftp.databases.pni import PNI
            return PNI().load()
        except ImportError:
            raise ValueError(
                "PySUS does not support SI-PNI in this version. "
                "Update PySUS or use TabNet for vaccination data."
            )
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
        self,
        system: str,
        state: str,
        year: int,
        group: str | None = None,
    ) -> pd.DataFrame:
        """Download DATASUS data and return a DataFrame.

        Uses parquet cache to avoid repeated downloads.
        Raises FileNotFoundError if no data is available,
        or ConnectionError if FTP is unreachable.

        Args:
            system: DATASUS system name.
            state: 2-letter UF code.
            year: Year of data.
            group: Optional group code (required for SINAN
                   to select disease, e.g. "DENG").
        """
        import pandas as pd

        system = validate_system(system)
        state = validate_state(state)
        validate_year(year, system)

        cache_key_suffix = f"_{group}" if group else ""
        cached = get_cached_dataframe(
            f"{system}{cache_key_suffix}", state, year
        )
        if cached is not None:
            return cached

        try:
            db = _get_pysus_db(system)
        except Exception as exc:
            raise ConnectionError(
                f"Could not connect to DATASUS FTP for {system}. "
                f"Check your internet connection. Details: {exc}"
            ) from exc

        info = SYSTEMS[system]
        selected_group = group if group else next(iter(info.groups))
        pysus_group = _resolve_pysus_group(system, selected_group)

        try:
            files = db.get_files(pysus_group, uf=state, year=year)
        except Exception as exc:
            raise ConnectionError(
                f"Error listing files from DATASUS for "
                f"{system}/{state}/{year}: {exc}"
            ) from exc

        if not files:
            raise FileNotFoundError(
                f"No data files found for {system} in {state}, "
                f"{year}. The data may not yet be available."
            )

        dfs: list[pd.DataFrame] = []
        for f in files:
            try:
                parquet = f.download()
                df = parquet.to_dataframe()
                dfs.append(df)
            except Exception as exc:
                logger.warning(
                    "Failed to download %s: %s", f, exc
                )
                continue

        if not dfs:
            raise ConnectionError(
                f"Downloaded 0 of {len(files)} files for "
                f"{system}/{state}/{year}. FTP may be unavailable."
            )

        combined = pd.concat(dfs, ignore_index=True)
        cache_dataframe(
            combined, f"{system}{cache_key_suffix}", state, year
        )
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
