# /// script
# dependencies = ["openpyxl", "xlrd"]
# ///
"""State GDP, population, debt and net current revenue, 2021-2025.

Usage: uv run scripts/build_context.py
Writes data/derived/state_context.csv. A value that IBGE has not published stays empty.
Population is the 2024 revision of the projections: one consistent series for the five years. The yearly
estimates (SIDRA 6579) skip 2022 and 2023, and 2021 predates the 2022 census.
GDP and population come from data/raw/ibge; debt and net current revenue from RGF Annex 2, 3rd period.
"""
import csv
import zipfile
from pathlib import Path

import openpyxl
import xlrd

from collect import annex2

DATA = Path(__file__).resolve().parent.parent / "data"
IBGE = DATA / "raw" / "ibge"
YEARS = range(2021, 2026)
DEBT = {"gross_debt_brl": "DividaConsolidada", "net_debt_brl": "DividaConsolidadaLiquida",
        "net_current_revenue_brl": "RGF2ReceitaCorrenteLiquida"}


def parse_population(rows):
    """{(state code, year): population} from rows of ANO, CÓD., SIGLA, LOCAL, POP_T."""
    return {(r[1], r[0]): r[4] for r in rows
            if isinstance(r[0], int) and r[0] in YEARS and isinstance(r[1], int) and r[1] >= 11}


def parse_gdp(rows):
    """{(state name, year): GDP in BRL million} from the rows of table 1."""
    header = next(r for r in rows if any(c == 2021 for c in r))
    cols = {int(c): i for i, c in enumerate(header) if isinstance(c, float) and int(c) in YEARS}
    return {(r[0].strip(), y): r[i] for r in rows for y, i in cols.items()
            if isinstance(r[0], str) and isinstance(r[i], float) and r is not header}


def parse_debt(rows):
    """Year-end values of RGF Annex 2 for the items in DEBT. Fail if an item is missing or repeated."""
    out = []
    for code in DEBT.values():
        v = [r["valor"] for r in rows if r["cod_conta"] == code and r["coluna"] == "Até o 3º Quadrimestre"]
        if len(v) != 1:
            raise ValueError(f"{code}: {len(v)} values")
        out.append(v[0])
    return out


def main():
    ws = openpyxl.load_workbook(IBGE / "projecoes_2024_tab4_indicadores.xlsx", read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True, max_col=5))
    pop = parse_population(rows)
    names = {r[1]: r[3].strip() for r in rows if isinstance(r[1], int) and r[1] >= 11}
    with zipfile.ZipFile(IBGE / "contas_regionais_2024_especiais_2010_2024.zip") as z:
        sheet = xlrd.open_workbook(file_contents=z.read("tab01.xls")).sheet_by_index(0)
    gdp = parse_gdp([sheet.row_values(i) for i in range(sheet.nrows)])
    if len(names) != 27 or len(pop) != 27 * len(YEARS):
        raise ValueError("expected 27 units in every year")
    missing = {n for n in names.values() if (n, 2021) not in gdp}
    if missing:
        raise ValueError(f"no GDP row for {missing}")
    with open(DATA / "derived" / "state_context.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["uf", "name", "year", "gdp_brl_million", "population", *DEBT])
        for uf, name in sorted(names.items()):
            for y in YEARS:
                g = gdp.get((name, y))
                w.writerow([uf, name, y, "" if g is None else round(g, 3), pop[uf, y], *parse_debt(annex2(uf, y))])
    print("units", len(names), "| years with GDP", sorted({y for n, y in gdp if n in names.values()}))


if __name__ == "__main__":
    main()
