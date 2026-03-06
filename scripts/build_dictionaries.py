#!/usr/bin/env python3
"""Download CID-10 and IBGE municipality data from official sources and convert to JSON.

Run once to generate the bundled data files:
    python scripts/build_dictionaries.py

Sources:
    CID-10: http://www2.datasus.gov.br/cid10/V2008/descrcsv.htm
    Municipalities: https://github.com/leogermani/estados-e-municipios-ibge
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path

import requests

DATA_DIR = Path(__file__).parent.parent / "src" / "datasus_mcp" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CID10_CSV_ZIP_URL = "http://www2.datasus.gov.br/cid10/V2008/downloads/CID10CSV.zip"
MUNICIPIOS_CSV_URL = (
    "https://raw.githubusercontent.com/leogermani/"
    "estados-e-municipios-ibge/master/municipios.csv"
)


def build_cid10():
    """Download CID-10 CSV ZIP and extract subcategories + chapters."""
    print("Downloading CID-10 CSV ZIP...")
    resp = requests.get(CID10_CSV_ZIP_URL, timeout=30)
    resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        subcategorias = _parse_cid10_subcat(zf)
        capitulos = _parse_cid10_chapters(zf)
        categorias = _parse_cid10_categorias(zf)

    subcat_codes = {e["code"] for e in subcategorias}
    for cat in categorias:
        if cat["code"] not in subcat_codes:
            subcategorias.append(cat)

    subcategorias.sort(key=lambda x: x["code"])

    out_sub = DATA_DIR / "cid10_subcategorias.json"
    with open(out_sub, "w", encoding="utf-8") as f:
        json.dump(subcategorias, f, ensure_ascii=False, indent=None, separators=(",", ":"))
    print(f"  -> {out_sub} ({len(subcategorias)} entries)")

    out_cap = DATA_DIR / "cid10_capitulos.json"
    with open(out_cap, "w", encoding="utf-8") as f:
        json.dump(capitulos, f, ensure_ascii=False, indent=2)
    print(f"  -> {out_cap} ({len(capitulos)} chapters)")


def _read_csv_from_zip(zf: zipfile.ZipFile, filename: str) -> list[list[str]]:
    """Read a CSV file from ZIP, decode as latin-1, split by semicolon."""
    for name in zf.namelist():
        if name.upper() == filename.upper():
            raw = zf.read(name)
            text = raw.decode("latin-1")
            reader = csv.reader(io.StringIO(text), delimiter=";")
            return list(reader)
    return []


def _parse_cid10_subcat(zf: zipfile.ZipFile) -> list[dict]:
    """Parse CID-10-SUBCATEGORIAS.CSV. Columns: SUBCAT;CLASSIF;RESTRSEXO;CAUSAOBITO;DESCRICAO;..."""
    rows = _read_csv_from_zip(zf, "CID-10-SUBCATEGORIAS.CSV")
    entries = []
    for row in rows[1:]:  # skip header
        if len(row) >= 5:
            code = row[0].strip()
            description = row[4].strip()
            if code and description:
                entries.append({"code": code, "description": description})
    return entries


def _parse_cid10_categorias(zf: zipfile.ZipFile) -> list[dict]:
    """Parse CID-10-CATEGORIAS.CSV. Columns: CAT;CLASSIF;DESCRICAO;..."""
    rows = _read_csv_from_zip(zf, "CID-10-CATEGORIAS.CSV")
    entries = []
    for row in rows[1:]:  # skip header
        if len(row) >= 3:
            code = row[0].strip()
            description = row[2].strip()
            if code and description:
                entries.append({"code": code, "description": description})
    return entries


def _parse_cid10_chapters(zf: zipfile.ZipFile) -> list[dict]:
    """Parse CID-10-CAPITULOS.CSV. Columns: NUMCAP;CATINIC;CATFIM;DESCRICAO;..."""
    rows = _read_csv_from_zip(zf, "CID-10-CAPITULOS.CSV")
    chapters = []
    for row in rows:
        if len(row) >= 4:
            num = row[0].strip()
            start = row[1].strip()
            end_code = row[2].strip()
            desc = row[3].strip()
            if num and start and desc and num.isdigit():
                chapters.append({
                    "chapter": num,
                    "start": start,
                    "end": end_code,
                    "description": desc,
                })
    return chapters


def build_municipios():
    """Download IBGE municipality CSV and convert to JSON."""
    print("Downloading IBGE municipalities CSV...")
    resp = requests.get(MUNICIPIOS_CSV_URL, timeout=30)
    resp.raise_for_status()

    text = resp.content.decode("utf-8")
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)

    # Header: COD UF, COD, NOME
    municipios = []
    for row in rows[1:]:
        if len(row) >= 3:
            uf_code = row[0].strip()
            code = row[1].strip()
            name = row[2].strip()
            if code and name:
                municipios.append({
                    "code": code,
                    "name": name,
                    "uf_code": uf_code,
                })

    municipios.sort(key=lambda x: x["code"])

    out = DATA_DIR / "municipios.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(municipios, f, ensure_ascii=False, indent=None, separators=(",", ":"))
    print(f"  -> {out} ({len(municipios)} municipalities)")


if __name__ == "__main__":
    build_cid10()
    build_municipios()
    print("Done!")
