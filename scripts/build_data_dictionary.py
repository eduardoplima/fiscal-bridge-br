# /// script
# dependencies = ["duckdb", "openpyxl"]
# ///
"""Profile every field of the interim and derived tables. Usage: uv run scripts/build_data_dictionary.py

Run after the other build and check scripts. Descriptions are written by hand in codebook/data_dictionary.csv; a field
without an official description stays empty there. Fails if a field is missing from that file.
Writes data/derived/data_profile.csv (type, empty rows, distinct values, examples) and
data/derived/funding_sources.csv (names of the funding sources, 2025 MSC layout).
"""
import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CLASSES = "interim/msc_classes"
# table: (dictionary group, files)
TABLES = {
    "msc": ("msc", "interim/msc/*/*/*.parquet"),
    "msc_months": ("msc", "interim/msc_months/*/*.parquet"),
    "msc_patrimonial": ("msc", f"{CLASSES}/msc_patrimonial/*.parquet"),
    "msc_orcamentaria": ("msc", f"{CLASSES}/msc_orcamentaria/*.parquet"),
    "msc_controle": ("msc", f"{CLASSES}/msc_controle/*.parquet"),
    "rreo6": ("rreo6", "interim/rreo6.parquet"),
    "rgf2": ("rgf2", "interim/rgf2.parquet"),
    "descriptions": ("descriptions", "interim/descriptions.parquet"),
    **{t: (t, f"derived/{t}.csv") for t in (
        "manifest", "nature_inventory", "rule_mapping", "generic_revenue_by_source", "paid_expenditure_check",
        "double_entry_check", "state_context")},
}
RANGE = {"DOUBLE", "BIGINT"}  # numbers that are quantities show their range instead of the most common values
CODES = {"cod_ibge", "classe_conta", "exercicio", "mes_referencia", "uf", "year", "periodo", "ano_inscricao"}


def relation(path):
    if path.endswith(".csv"):  # codes are text: leading digits matter and 8-digit codes are not quantities
        head = (DATA / path).read_text(encoding="utf-8").split("\n", 1)[0].split(",")
        text = [c for c in ("code", "gfs", "alternative", "pattern", "source") if c in head]
        types = "{" + ", ".join(f"'{c}': 'VARCHAR'" for c in text) + "}"
        return f"read_csv('{DATA / path}', header = true" + (f", types = {types})" if text else ")")
    return f"read_parquet('{DATA / path}', union_by_name = true)"


def documented():
    with open(ROOT / "codebook/data_dictionary.csv", encoding="utf-8", newline="") as f:
        return {(r["table_group"], r["field"]) for r in csv.DictReader(f)}


def fields(path):
    return [(r[0], r[1]) for r in duckdb.sql(f"describe select * from {relation(path)}").fetchall()]


def missing_fields():
    known = documented()
    return [(t, f) for t, (group, path) in TABLES.items() for f, _ in fields(path) if (group, f) not in known]


def profile(path, field, kind):
    rows, filled, distinct = duckdb.sql(
        f'select count(*), count("{field}"), count(distinct "{field}") from {relation(path)}').fetchall()[0]
    if kind in RANGE and field not in CODES:
        low, high = duckdb.sql(f'select min("{field}"), max("{field}") from {relation(path)}').fetchall()[0]
        examples = "" if low is None else f"{low} … {high}"
    else:
        top = duckdb.sql(f'''select "{field}"::varchar from {relation(path)} where "{field}" is not null
            group by 1 order by count(*) desc, 1 limit 3''').fetchall()
        examples = " | ".join(v[0][:60] for v in top)
    return rows, rows - filled, distinct, examples


def funding_sources():
    import openpyxl
    sheet = openpyxl.load_workbook(DATA / "raw/stn/2025_leiaute_msc.xlsx", read_only=True, data_only=True)["FR"]
    out = {}
    for row in sheet.iter_rows(values_only=True):
        cells = [str(v).strip() for v in row if v is not None]
        if len(cells) >= 2 and cells[0].isdigit() and len(cells[0]) == 3:
            out.setdefault(cells[0], cells[1])
    return sorted(out.items())


def write(name, header, rows):
    with open(DATA / "derived" / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def main():
    duckdb.sql("set timezone = 'UTC'")
    missing = missing_fields()
    if missing:
        raise SystemExit(f"fields missing from codebook/data_dictionary.csv: {missing}")
    write("data_profile.csv", ["table", "table_group", "path", "field", "type", "rows", "empty", "distinct_values",
                               "examples"],
          [[t, g, path, f, kind, *profile(path, f, kind)] for t, (g, path) in TABLES.items() for f, kind in fields(path)])
    write("funding_sources.csv", ["code", "name"], funding_sources())


if __name__ == "__main__":
    main()
