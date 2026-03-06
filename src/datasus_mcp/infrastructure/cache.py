"""Local file cache for DATASUS data, including parquet DataFrame caching."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

logger = logging.getLogger(__name__)


def get_cache_dir() -> Path:
    """Return the root cache directory, creating it if needed."""
    cache_dir = Path(
        os.environ.get("DATASUS_CACHE_DIR", "~/.datasus-mcp")
    ).expanduser()
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def get_data_dir() -> Path:
    """Return the directory for downloaded data files."""
    data_dir = get_cache_dir() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_dict_dir() -> Path:
    """Return the directory for dictionary/reference files."""
    dict_dir = get_cache_dir() / "dicts"
    dict_dir.mkdir(parents=True, exist_ok=True)
    return dict_dir


def _parquet_path(system: str, state: str, year: int) -> Path:
    """Return the cache file path for a system/state/year combo."""
    sysdir = get_data_dir() / system.upper()
    sysdir.mkdir(parents=True, exist_ok=True)
    return sysdir / f"{state.upper()}_{year}.parquet"


def get_cached_dataframe(
    system: str, state: str, year: int
) -> pd.DataFrame | None:
    """Return a cached DataFrame if it exists, else None."""
    import pandas as pd

    path = _parquet_path(system, state, year)
    if path.exists():
        logger.info("Cache hit: %s", path)
        return pd.read_parquet(path)
    return None


def cache_dataframe(
    df: pd.DataFrame, system: str, state: str, year: int
) -> Path:
    """Save a DataFrame to the parquet cache and return the path."""
    path = _parquet_path(system, state, year)
    df.to_parquet(path, index=False)
    logger.info("Cached %d rows to %s", len(df), path)
    return path
