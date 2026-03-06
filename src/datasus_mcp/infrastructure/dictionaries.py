"""ICD-10 and IBGE municipality dictionaries backed by bundled JSON data."""

from __future__ import annotations

import json
from pathlib import Path

_DATA_DIR = Path(__file__).parent.parent / "data"


class ICD10Dictionary:
    """Lookup ICD-10 codes and search by description.

    Data is loaded lazily from the bundled JSON on first access.
    """

    _subcategorias: dict[str, str] | None = None
    _capitulos: list[dict] | None = None

    @classmethod
    def _load(cls) -> None:
        if cls._subcategorias is not None:
            return
        with open(_DATA_DIR / "cid10_subcategorias.json", encoding="utf-8") as f:
            raw = json.load(f)
        cls._subcategorias = {entry["code"]: entry["description"] for entry in raw}

        with open(_DATA_DIR / "cid10_capitulos.json", encoding="utf-8") as f:
            cls._capitulos = json.load(f)

    @classmethod
    def lookup(cls, code: str) -> str | None:
        """Return the Portuguese description for an ICD-10 code, or None."""
        cls._load()
        assert cls._subcategorias is not None
        normalized = code.upper().replace(".", "")
        return cls._subcategorias.get(normalized)

    @classmethod
    def search(cls, term: str, limit: int = 20) -> list[dict]:
        """Search ICD-10 entries by description substring (case-insensitive)."""
        cls._load()
        assert cls._subcategorias is not None
        term_lower = term.lower()
        results: list[dict] = []
        for code, desc in cls._subcategorias.items():
            if term_lower in desc.lower():
                results.append({"code": code, "description": desc})
                if len(results) >= limit:
                    break
        return results

    @classmethod
    def get_chapter(cls, code: str) -> str | None:
        """Return the chapter description for an ICD-10 code."""
        cls._load()
        assert cls._capitulos is not None
        normalized = code.upper().replace(".", "")
        letter_prefix = normalized[:1] if normalized else ""
        for ch in cls._capitulos:
            start = ch["start"]
            end = ch["end"]
            if start <= letter_prefix + normalized[1:4].ljust(3, "0") <= end + "999":
                return ch["description"]
        # Fallback: match by first letter range
        for ch in cls._capitulos:
            if ch["start"][0] <= letter_prefix <= ch["end"][0]:
                return ch["description"]
        return None

    @classmethod
    def get_chapters(cls) -> list[dict]:
        """Return all ICD-10 chapters."""
        cls._load()
        assert cls._capitulos is not None
        return list(cls._capitulos)


class MunicipioDictionary:
    """Lookup IBGE municipality codes and search by name.

    Data is loaded lazily from the bundled JSON on first access.
    """

    _municipios: dict[str, dict] | None = None

    @classmethod
    def _load(cls) -> None:
        if cls._municipios is not None:
            return
        with open(_DATA_DIR / "municipios.json", encoding="utf-8") as f:
            raw = json.load(f)
        cls._municipios = {
            entry["code"]: {"name": entry["name"], "uf_code": entry["uf_code"]}
            for entry in raw
        }

    @classmethod
    def lookup(cls, code: str) -> dict | None:
        """Return municipality info for an IBGE code, or None."""
        cls._load()
        assert cls._municipios is not None
        normalized = code.strip()
        return cls._municipios.get(normalized)

    @classmethod
    def search(
        cls, term: str, state: str | None = None, limit: int = 20
    ) -> list[dict]:
        """Search municipalities by name substring (case-insensitive)."""
        cls._load()
        assert cls._municipios is not None
        term_lower = term.lower()
        results: list[dict] = []
        for code, info in cls._municipios.items():
            if state and info["uf_code"] != state:
                continue
            if term_lower in info["name"].lower():
                results.append({"code": code, **info})
                if len(results) >= limit:
                    break
        return results
