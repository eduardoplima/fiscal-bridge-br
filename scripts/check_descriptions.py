# /// script
# dependencies = ["openpyxl"]
# ///
"""Share of MSC codes with an official description in the 2023 layout.

Usage: uv run scripts/check_descriptions.py
Source: zip of previous years' MSC documents, linked from the Siconfi MSC page,
https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29893
saved as data/raw/stn/msc_documentos_anos_anteriores.zip.
"""
import io
import json
import zipfile
from pathlib import Path

import openpyxl

from siconfi import fetch_all
from verify_source import REPRODUCED, YEAR, msc_params

ROOT = Path(__file__).resolve().parent.parent
# sheet prefix, header of the code column (the title is the next column), MSC field
TABLES = {"account": ("PcaspEstendido", "CONTA", "conta_contabil"),
          "expenditure": ("ND", "CÓDIGO", "natureza_despesa"),
          "revenue": ("NR", "NR", "natureza_receita")}


def read_table(rows, header):
    """Return {code: title}, locating the code column by its header."""
    col, out = None, {}
    for r in rows:
        if col is None:
            names = [str(c).strip().upper() if c is not None else "" for c in r]
            col = names.index(header) if header in names else None
        elif len(r) > col + 1 and r[col] and r[col + 1] and str(r[col]).strip().isdigit():
            out[str(r[col]).strip()] = str(r[col + 1]).strip()
    if not out:
        raise ValueError(f"no table with header {header}")
    return out


def load_descriptions(year=YEAR):
    if year == 2025:  # https://thot-arquivos.tesouro.gov.br/publicacao-anexo/27403
        name = "2025_leiaute_msc.xlsx"
        content = (ROOT / "data/raw/stn" / name).read_bytes()
    else:
        z = zipfile.ZipFile(ROOT / "data/raw/stn/msc_documentos_anos_anteriores.zip")
        name = next(n for n in z.namelist() if n.startswith(f"{year}/") and "Leiaute" in n)
        content = z.read(name)
    wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    out = {}
    for key, (prefix, header, _) in TABLES.items():
        sheet = next(s for s in wb.sheetnames if s.startswith(prefix))
        out[key] = read_table(wb[sheet].iter_rows(values_only=True), header)
    return name, out


def main():
    name, desc = load_descriptions()
    result = {"file": name}
    for uf in REPRODUCED:
        rows = fetch_all("msc_orcamentaria", **msc_params(uf, "MSCC"))
        for key, (_, _, field) in TABLES.items():
            codes = {r[field] for r in rows if r[field]}
            missing = sorted(codes - desc[key].keys())
            result[f"{uf}_{key}"] = {"codes": len(codes), "without_description": missing}
    (ROOT / f"data/derived/descriptions_{YEAR}.json").write_text(
        json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
