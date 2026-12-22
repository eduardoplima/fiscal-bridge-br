# /// script
# dependencies = ["openpyxl", "pyarrow"]
# ///
"""Convert the raw cache to Parquet and write the manifest of the raw files.

Usage: uv run scripts/build_interim.py   (after scripts/collect.py pilot)
Codes are stored as text, so that leading zeros are kept.
"""
import csv
import gzip
import hashlib
import json
import shutil
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from check_descriptions import load_descriptions
from siconfi import RAW, fetch_all
from collect import YEARS
from verify_source import UFS, annex6, msc_params

DATA = Path(__file__).resolve().parent.parent / "data"
INTERIM = DATA / "interim"
INTS = {"cod_ibge", "classe_conta", "exercicio", "mes_referencia", "ano_inscricao",
        "entrada_msc", "periodo", "populacao"}


def to_table(rows):
    fields = list(rows[0])
    if any(set(r) != set(fields) for r in rows):
        raise ValueError("records do not share the same fields")
    kind = lambda f: pa.float64() if f == "valor" else pa.int64() if f in INTS else pa.string()
    schema = pa.schema([(f, kind(f)) for f in fields])
    conv = lambda f, v: v if v is None else float(v) if f == "valor" else int(v) if f in INTS else str(v)
    return pa.Table.from_pylist([{f: conv(f, r[f]) for f in fields} for r in rows], schema=schema)


def write(table, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path, compression="zstd")
    if pq.ParquetFile(path).metadata.num_rows != table.num_rows:
        raise RuntimeError(f"row count changed: {path}")


def manifest():
    with open(DATA / "derived" / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "url", "retrieved_at", "items", "sha256_of_body"])
        for p in sorted(RAW.rglob("*.json.gz")):
            with gzip.open(p, "rt", encoding="utf-8") as g:
                rec = json.load(g)
            body = json.dumps(rec["body"]["items"], sort_keys=True, ensure_ascii=False).encode()
            w.writerow([p.relative_to(DATA), rec["url"], rec["retrieved_at"],
                        len(rec["body"]["items"]), hashlib.sha256(body).hexdigest()])


def main():
    if INTERIM.exists():
        shutil.rmtree(INTERIM)  # generated only by this script
    counts, rreo, desc = {}, [], []
    for year in YEARS:
        for uf in UFS:
            rows = fetch_all("msc_orcamentaria", **msc_params(uf, "MSCC", year))
            counts[year, uf] = len(rows)
            if rows:
                write(to_table(rows), INTERIM / "msc" / f"year={year}" / f"uf={uf}" / "part.parquet")
            rreo += annex6(uf, year)
        for kind, table in load_descriptions(year)[1].items():
            desc += [{"year": year, "type": kind, "code": c, "description": t} for c, t in table.items()]
    write(to_table(rreo), INTERIM / "rreo6.parquet")
    write(pa.Table.from_pylist(desc), INTERIM / "descriptions.parquet")
    manifest()
    for year in YEARS:
        n = [counts[year, u] for u in UFS]
        print(year, "msc rows", sum(n), "| units with data", sum(x > 0 for x in n),
              "| missing", [u for u, x in zip(UFS, n) if not x])
    print("rreo6 rows", len(rreo), "| descriptions", len(desc))


if __name__ == "__main__":
    main()
