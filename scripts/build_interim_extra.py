# /// script
# dependencies = ["openpyxl", "pyarrow"]
# ///
"""Convert the other MSC classes, the other months and the debt annex to Parquet; refresh the manifest.

Usage: uv run scripts/build_interim_extra.py
Run after scripts/build_interim.py, which deletes data/interim, and after
scripts/collect.py classes debt months.
Writes under data/interim: msc_classes/<endpoint>/year=Y.parquet, msc_months/year=Y/month=MM.parquet, rgf2.parquet
"""
from concurrent.futures import ProcessPoolExecutor

import pyarrow.parquet as pq

from build_interim import INTERIM, manifest, to_table, write
from collect import CLASSES, YEARS, annex2
from siconfi import fetch_all
from verify_source import UFS, msc_params


def convert(job):
    """Write one file, one row group per unit and class. Return its path and row count."""
    kind, year, x = job
    if kind == "month":
        path = INTERIM / "msc_months" / f"year={year}" / f"month={x:02d}.parquet"
        calls = [("msc_orcamentaria", {**msc_params(u, "MSCC", year), "me_referencia": x}) for u in UFS]
    else:
        path = INTERIM / "msc_classes" / x / f"year={year}.parquet"
        calls = [(x, {**msc_params(u, "MSCC", year), "classe_conta": c}) for u in UFS for c in CLASSES[x]]
    path.parent.mkdir(parents=True, exist_ok=True)
    n, writer = 0, None
    for endpoint, params in calls:
        rows = fetch_all(endpoint, **params)
        if not rows:
            raise ValueError(f"no data: {endpoint} {params}")
        table = to_table(rows)
        writer = writer or pq.ParquetWriter(path, table.schema, compression="zstd")
        writer.write_table(table)
        n += len(rows)
    writer.close()
    if pq.ParquetFile(path).metadata.num_rows != n:
        raise RuntimeError(f"row count changed: {path}")
    return str(path.relative_to(INTERIM)), n


def main():
    jobs = [("month", y, m) for y in YEARS for m in range(1, 12)] + [("class", y, e) for y in YEARS for e in CLASSES]
    with ProcessPoolExecutor(4) as pool:
        done = dict(pool.map(convert, jobs))
    write(to_table([r for y in YEARS for u in UFS for r in annex2(u, y)]), INTERIM / "rgf2.parquet")
    manifest()
    for kind in ("msc_months", *(f"msc_classes/{e}" for e in CLASSES)):
        print(kind, "files", sum(k.startswith(kind + "/") for k in done),
              "rows", sum(v for k, v in done.items() if k.startswith(kind + "/")))


if __name__ == "__main__":
    main()
